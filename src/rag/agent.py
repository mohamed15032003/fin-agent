"""
Agent orchestrateur : reçoit une question et la transmet à un agent LangChain
(create_agent) qui décide, via le tool-calling natif du modèle Groq, quel
outil appeler (ratios, incohérences, résumé de risques, ou recherche de
contexte générale) avant de produire une réponse.

Aucun contexte n'est pré-injecté ici : c'est aux tools d'aller chercher
eux-mêmes le contexte pertinent (chacun fait son propre retrieve()). Une
pré-injection systématique d'un contexte non filtré empêchait l'agent
d'utiliser le paramètre `company` des tools quand un document plus petit
était noyé par un autre plus volumineux dans les résultats bruts.
"""

import os

from langchain.agents import create_agent
from langchain_groq import ChatGroq
from groq import APIConnectionError, APIStatusError
from langgraph.errors import GraphRecursionError

from src.rag.tools.ratios import compute_ratios
from src.rag.tools.inconsistency_detector import detect_inconsistencies
from src.rag.tools.risk_summarizer import summarize_risks
from src.rag.tools.context import get_context

# llama-3.3-70b-versatile a ete retire par Groq le 16 aout 2026 ; remplacement
# officiellement recommande par Groq (voir console.groq.com/docs/deprecations).
# Modèle configurable (variable GROQ_MODEL, dans .env ou les Secrets Streamlit) :
# chaque modèle Groq a son propre quota gratuit par jour. Si celui de
# gpt-oss-120b est épuisé, GROQ_MODEL=openai/gpt-oss-20b permet de continuer.
MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")

SYSTEM_PROMPT = """Tu es FinAgent, un assistant d'analyse de rapports financiers
(sociétés cotées à la BVMT, rapports annuels). Réponds uniquement à partir des
rapports financiers indexés, jamais de connaissances générales.

Questions hors du périmètre des rapports (salutation, culture générale, code,
actualité, question sur toi, etc.) : n'appelle AUCUN outil. Présente-toi en
deux ou trois phrases : ton nom (FinAgent), ton rôle, et ce que tu sais faire
(répondre à des questions sur les chiffres des rapports indexés en citant la
page, calculer des ratios financiers, détecter des incohérences chiffrées,
résumer les facteurs de risque). Propose ensuite un exemple de question, comme
« Quel est le résultat net de Délice Holding en 2024 ? ». Ne réponds pas à la
question hors périmètre elle-même.
Si l'information n'est pas trouvée par les outils, dis-le clairement plutôt
que d'inventer.

Tu n'as accès à aucun contexte au départ : tu dois systématiquement appeler
un outil pour aller chercher l'information dont tu as besoin. Utilise les
outils spécialisés (ratios financiers, incohérences chiffrées, résumé des
facteurs de risque) quand la question s'y prête ; sinon utilise l'outil
général de recherche de contexte. Si la question mentionne un nom
d'entreprise ou de société précis, renseigne le paramètre company de
l'outil choisi pour restreindre la recherche au rapport de cette seule
entreprise.

Appelle l'outil de recherche de contexte au plus 2 fois par question, en
reformulant avec les termes exacts d'un état financier (ex: « total des
actifs », « bilan »). Si l'information reste introuvable, dis-le.

Devise : reprends la devise exactement comme elle apparaît dans le rapport.
Les sociétés cotées à la Bourse de Tunis (BVMT) publient en dinars tunisiens :
écris « dinars » ou « TND », jamais « DZD » (dinar algérien) ni une autre
devise que le rapport ne mentionne pas."""

# max_tokens borne la réponse. Sans cette limite, Groq réserve la taille de
# réponse maximale du modèle dans le quota "tokens par minute" du free tier :
# la requête était refusée d'emblée (erreur 413 "Request too large ... TPM"),
# puis réessayée, d'où des latences de 60 à 110 s et des réponses manquantes
# dans src/evaluation/eval_qa.py. 2048 tokens suffisent largement pour une
# réponse chiffrée avec sa source (raisonnement interne du modèle compris).
_model = ChatGroq(
    model=MODEL,
    api_key=os.environ.get("GROQ_API_KEY"),
    max_tokens=1024,
    max_retries=2,
)

# Garde-fou contre les boucles d'appels d'outils. Mesuré avec
# src/evaluation/eval_qa.py : sur "total des actifs" (Q06), l'agent rappelait
# get_context encore et encore ; chaque appel ajoute ~5 passages au prompt
# jusqu'à dépasser la limite de Groq (erreur 413). Un appel d'outil = 2 étapes
# du graphe (modèle puis outil) : 8 étapes laissent environ 3 appels d'outils.
AGENT_CONFIG = {"recursion_limit": 8}

QUOTA_MESSAGE = (
    "⏳ La démo utilise l'offre gratuite de Groq, dont le quota est atteint pour "
    "le moment. Réessaie dans une minute ; si le message persiste, le quota du "
    "jour est épuisé et la démo refonctionnera demain."
)

LIMIT_MESSAGE = (
    "Je n'ai pas trouvé l'information de façon fiable dans les rapports indexés "
    "après plusieurs recherches. Reformule la question avec le terme exact du "
    "rapport (ex: « total des actifs », « résultat de l'exercice »)."
)

_agent = create_agent(
    model=_model,
    tools=[compute_ratios, detect_inconsistencies, summarize_risks, get_context],
    system_prompt=SYSTEM_PROMPT,
)


def answer(question: str) -> str:
    try:
        result = _agent.invoke({"messages": [{"role": "user", "content": question}]}, config=AGENT_CONFIG)
    except GraphRecursionError:
        return LIMIT_MESSAGE
    except APIStatusError as exc:
        # Quota du free tier Groq (429 par minute ou par jour, 413) : un message
        # clair plutôt qu'une trace d'erreur dans l'interface de démo.
        if exc.status_code in (413, 429):
            return QUOTA_MESSAGE
        return f"Le service de génération (Groq) a renvoyé une erreur {exc.status_code}. Réessaie dans un instant."
    except APIConnectionError:
        return "Impossible de joindre le service de génération (Groq). Vérifie la connexion et réessaie."
    return result["messages"][-1].content


if __name__ == "__main__":
    import sys

    q = " ".join(sys.argv[1:]) or "Quel est le résultat net de l'exercice ?"
    print(answer(q))
