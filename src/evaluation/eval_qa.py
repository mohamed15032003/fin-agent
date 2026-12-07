"""
Évaluation de FinAgent sur un jeu de questions de référence (golden_set.json).

Trois niveaux, du moins cher au plus cher :

1. retrieval  : le bon passage est-il retrouvé ? (hit@1, hit@3, hit@5, MRR)
                Pas d'appel LLM, juste ChromaDB.
2. tools      : les outils déterministes donnent-ils les bons chiffres ?
                (ratios recalculés à la main, incohérence injectée détectée)
                Pas d'appel LLM non plus.
3. agent      : réponse finale de l'agent (Groq) correcte ? bon outil appelé ?
                Coûte des appels API, donc désactivé par défaut.

Usage :
    python -m src.evaluation.eval_qa                 # retrieval + tools
    python -m src.evaluation.eval_qa --agent         # + agent de bout en bout
    python -m src.evaluation.eval_qa --only retrieval

Les résultats sont affichés et écrits dans docs/evaluation_results_<modèle>.md.

Prérequis : l'index ChromaDB doit être construit (python -m src.ingestion.indexer)
et, pour --agent, GROQ_API_KEY doit être défini dans .env.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import time
import unicodedata
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

GOLDEN_PATH = Path(__file__).with_name("golden_set.json")
REPORT_PATH = Path("docs") / "evaluation_results.md"  # suffixé par le modèle utilisé

# Tolérance relative par défaut pour comparer un chiffre attendu à un chiffre
# trouvé dans la réponse : 1 %, pour accepter un arrondi en millions
# ("58,9 millions" pour 58 901 016) sans accepter un mauvais chiffre.
DEFAULT_TOL = 0.01


# ---------------------------------------------------------------------------
# Utilitaires de comparaison
# ---------------------------------------------------------------------------

def _strip_accents(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in decomposed if not unicodedata.combining(c))


_NUM_RE = re.compile(
    r"(?P<value>\d{1,3}(?:[   ]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?)"
    r"\s*(?P<mag>milliards?|millions?|mds?|md|m|k|milliers?|mille)?\b",
    re.IGNORECASE,
)
_MAG = {"milliard": 1e9, "milliards": 1e9, "md": 1e6, "mds": 1e9, "million": 1e6, "millions": 1e6,
        "m": 1e6, "k": 1e3, "millier": 1e3, "milliers": 1e3, "mille": 1e3}


def numbers_in(text: str) -> list[float]:
    """Tous les nombres d'un texte, au format français ou anglais, avec leur
    unité de grandeur appliquée ("58,9 millions" -> 58 900 000). Chaque nombre
    est aussi renvoyé brut (sans unité), pour ne pas rater "1,073 dinar"."""
    found = []
    for m in _NUM_RE.finditer(text):
        raw = re.sub(r"[   ]", "", m.group("value"))
        # "1,073" ou "45.2" -> séparateur décimal ; "1,234,567" n'apparaît pas en français
        raw = raw.replace(",", ".")
        try:
            value = float(raw)
        except ValueError:
            continue
        found.append(value)
        mag = (m.group("mag") or "").lower()
        if mag in _MAG:
            found.append(value * _MAG[mag])
    return found


def answer_is_correct(answer: str, expected: dict) -> bool:
    if "number" in expected:
        target = expected["number"]
        tol = expected.get("tol", DEFAULT_TOL)
        return any(abs(n - target) <= tol * abs(target) for n in numbers_in(answer))
    if "keywords" in expected:
        norm = _strip_accents(answer)
        return all(_strip_accents(k) in norm for k in expected["keywords"])
    raise ValueError(f"Format attendu inconnu : {expected}")


def pct(x: float) -> str:
    return f"{x * 100:.0f} %"


# ---------------------------------------------------------------------------
# 1. Retrieval
# ---------------------------------------------------------------------------

def eval_retrieval(golden: list[dict], k: int = 5) -> dict:
    from src.rag.retriever import retrieve

    # Les questions hors périmètre (sans page attendue) ne testent pas le retrieval.
    golden = [g for g in golden if g["expected_pages"]]
    rows, ranks = [], []
    for item in golden:
        hits = retrieve(item["question"], k=k, source_filter=item["company"])
        rank = next(
            (i + 1 for i, h in enumerate(hits)
             if h["source"] == item["source"] and int(h["page"]) in item["expected_pages"]),
            None,
        )
        ranks.append(rank)
        got = ", ".join(f"p.{h['page']}" for h in hits)
        rows.append((item["id"], item["question"], rank, got, item["expected_pages"]))

    n = len(golden)
    metrics = {
        "hit@1": sum(1 for r in ranks if r and r <= 1) / n,
        "hit@3": sum(1 for r in ranks if r and r <= 3) / n,
        f"hit@{k}": sum(1 for r in ranks if r) / n,
        "MRR": sum(1 / r for r in ranks if r) / n,
    }
    return {"metrics": metrics, "rows": rows}


# ---------------------------------------------------------------------------
# 2. Outils déterministes (ratios, incohérences)
# ---------------------------------------------------------------------------

# Valeurs recalculées à la main à partir des PDF (voir golden_set.json pour
# les chiffres sources). Tolérance absolue sur la valeur affichée.
#   Délice 2024 : RN 58 901 016 / produits d'expl. 61 732 497 / CP 621 435 474
#                 actifs courants 50 374 600 / passifs courants 30 170 + 1 637 294
#   Exemple     : RN 6,1 / CA 45,2 / CP 32,4 / dette nette 12,7 (millions)
RATIO_CASES = [
    ("Délice Holding", "Marge nette", 95.41, 0.10),
    ("Délice Holding", "ROE", 9.48, 0.05),
    ("Délice Holding", "Ratio de liquidité générale", 30.21, 0.10),
    ("Société Exemple SA", "Marge nette", 13.50, 0.10),
    ("Société Exemple SA", "ROE", 18.83, 0.05),
    ("Société Exemple SA", "Ratio d'endettement", 0.39, 0.01),
]

# (entreprise, libellé qui DOIT être signalé, ou None si aucune incohérence attendue)
INCONSISTENCY_CASES = [
    ("Société Exemple SA", "Chiffre d'affaires"),  # 45,2 (p.1) vs 45,3 (p.2), injectée volontairement
    ("Délice Holding", None),                       # rapport audité, aucune incohérence attendue
]


def _ratio_value(output: str, name: str) -> float | None:
    for line in output.splitlines():
        if line.strip().startswith(f"- {name}") and "non calculable" not in line:
            m = re.search(r"=\s*(-?\d+(?:\.\d+)?)", line)
            if m:
                return float(m.group(1))
    return None


def eval_tools() -> dict:
    from src.rag.tools.inconsistency_detector import detect_inconsistencies
    from src.rag.tools.ratios import compute_ratios

    rows = []
    outputs = {}
    for company, name, expected, tol in RATIO_CASES:
        if company not in outputs:
            outputs[company] = compute_ratios.invoke({"query": "ratios", "company": company})
        got = _ratio_value(outputs[company], name)
        ok = got is not None and abs(got - expected) <= tol
        if got is None:  # afficher la raison donnée par l'outil (ex: donnée manquante)
            reason = next((l for l in outputs[company].splitlines() if l.strip().startswith(f"- {name}")), "")
            got = reason.split(":", 1)[-1].strip() or "absent de la sortie"
        rows.append(("ratio", company, name, expected, got, ok))

    for company, label in INCONSISTENCY_CASES:
        out = detect_inconsistencies.invoke({"query": "incohérences", "company": company})
        flagged = out.startswith("Incohérences détectées")
        if label:
            ok = flagged and f"- {label}" in out
            exp, got = f"signale « {label} »", "signalé" if ok else ("autre signalement" if flagged else "rien signalé")
        else:
            ok = not flagged
            exp, got = "aucune", "aucune" if ok else out.split("\n")[1][:80]
        rows.append(("incohérence", company, label or "-", exp, got, ok))

    score = sum(r[-1] for r in rows) / len(rows)
    return {"metrics": {"tools_accuracy": score}, "rows": rows, "raw": outputs}


# ---------------------------------------------------------------------------
# 3. Agent de bout en bout (appels Groq)
# ---------------------------------------------------------------------------

RATE_LIMIT_RETRIES = 3
RATE_LIMIT_WAIT_S = 60


def eval_agent(golden: list[dict], pause: float = 6.0) -> dict:
    from langgraph.errors import GraphRecursionError

    from src.rag.agent import AGENT_CONFIG, LIMIT_MESSAGE, _agent

    rows = []
    for item in golden:
        # Quota "tokens par minute" du free tier Groq (erreur 429) : on attend que
        # la fenêtre d'une minute se libère puis on réessaie. On mesure la qualité
        # de l'agent, pas le quota ; la latence ne compte que la tentative réussie.
        for attempt in range(1 + RATE_LIMIT_RETRIES):
            start = time.perf_counter()
            try:
                result = _agent.invoke(
                    {"messages": [{"role": "user", "content": item["question"]}]}, config=AGENT_CONFIG
                )
                messages = result["messages"]
                answer = messages[-1].content
                tools = [tc["name"] for m in messages for tc in (getattr(m, "tool_calls", None) or [])]
                break
            except GraphRecursionError:  # garde-fou de l'agent : compte comme une mauvaise réponse
                answer, tools = LIMIT_MESSAGE, ["(limite d'appels atteinte)"]
                break
            except Exception as exc:  # quota Groq, réseau... on note l'échec et on continue
                answer, tools = f"ERREUR API: {type(exc).__name__}: {exc}", []
                if "tokens per day" in str(exc):
                    # Quota du JOUR épuisé : attendre une minute ne sert à rien.
                    print("  !! Quota Groq du jour épuisé (TPD) : arrêt de l'évaluation de l'agent.")
                    print("     Réessaie demain, ou avec un autre modèle : GROQ_MODEL=openai/gpt-oss-20b")
                    raise SystemExit(1)
                if "429" in str(exc) and attempt < RATE_LIMIT_RETRIES:
                    print(f"  ... {item['id']} : quota Groq atteint (429), attente {RATE_LIMIT_WAIT_S} s")
                    time.sleep(RATE_LIMIT_WAIT_S)
                    continue
                break
        latency = time.perf_counter() - start
        correct = answer_is_correct(answer, item["expected"])
        # "aucun" : question hors périmètre, l'agent doit se présenter sans appeler d'outil
        tool_ok = (not tools) if item["expected_tool"] == "aucun" else item["expected_tool"] in tools
        rows.append((item["id"], item["question"], correct, tool_ok,
                     ", ".join(tools) or "-", latency, answer))
        status = "ERR" if answer.startswith("ERREUR API") else ("OK " if correct else "KO ")
        print(f"  [{status}] {item['id']} ({latency:.1f}s) outils={tools}")
        if status != "OK ":
            print("        -> " + " ".join(answer.split())[:220])
        time.sleep(pause)  # limite de débit du free tier Groq

    n = len(rows)
    errors = sum(1 for r in rows if r[6].startswith("ERREUR API"))
    answered = [r for r in rows if not r[6].startswith("ERREUR API")]
    metrics = {
        "api_errors": errors / n,
        # Précision calculée seulement sur les questions où l'API a répondu :
        # une erreur 429 (quota Groq) ne dit rien de la qualité de l'agent.
        "answer_accuracy_when_answered": (sum(r[2] for r in answered) / len(answered)) if answered else 0.0,
        "answer_accuracy": sum(r[2] for r in rows) / n,
        "tool_choice_accuracy": sum(r[3] for r in rows) / n,
        "mean_latency_s": sum(r[5] for r in rows) / n,
    }
    return {"metrics": metrics, "rows": rows}


# ---------------------------------------------------------------------------
# Rapport
# ---------------------------------------------------------------------------

def write_report(golden: list[dict], results: dict) -> str:
    from src.rag.retriever import COLLECTION_NAME, EMBEDDING_MODEL, MODEL_SLUG

    lines = [
        "# Résultats d'évaluation de FinAgent",
        "",
        f"_Généré le {dt.datetime.now():%Y-%m-%d %H:%M} par `python -m src.evaluation.eval_qa`, "
        f"sur {len(golden)} questions de référence (`src/evaluation/golden_set.json`)._",
        "",
        f"Modèle d'embeddings : `{EMBEDDING_MODEL}` (collection `{COLLECTION_NAME}`).",
        f"Modèle LLM (agent) : `{os.environ.get('GROQ_MODEL', 'openai/gpt-oss-120b')}`.",
        "",
        "## Synthèse",
        "",
        "| Niveau | Métrique | Score |",
        "|---|---|---|",
    ]
    for level, res in results.items():
        for name, value in res["metrics"].items():
            shown = f"{value:.2f} s" if name.endswith("_s") else (f"{value:.2f}" if name == "MRR" else pct(value))
            lines.append(f"| {level} | {name} | {shown} |")

    if "retrieval" in results:
        lines += ["", "## Retrieval (top-5, filtré par entreprise)", "",
                  "| ID | Question | Rang du bon passage | Pages retrouvées | Pages attendues |", "|---|---|---|---|---|"]
        for qid, q, rank, got, exp in results["retrieval"]["rows"]:
            lines.append(f"| {qid} | {q} | {rank or '❌ absent'} | {got} | {', '.join(map(str, exp))} |")

    if "tools" in results:
        lines += ["", "## Outils déterministes", "",
                  "| Type | Entreprise | Élément | Attendu | Obtenu | OK |", "|---|---|---|---|---|---|"]
        for kind, company, name, exp, got, ok in results["tools"]["rows"]:
            lines.append(f"| {kind} | {company} | {name} | {exp} | {got} | {'✅' if ok else '❌'} |")

    if "agent" in results:
        lines += ["", "## Agent de bout en bout (Groq)", "",
                  "| ID | Réponse correcte | Bon outil | Outils appelés | Latence | Réponse (début) |", "|---|---|---|---|---|---|"]
        for qid, _q, correct, tool_ok, tools, latency, answer in results["agent"]["rows"]:
            mark = "⚠️ API" if answer.startswith("ERREUR API") else ("✅" if correct else "❌")
            short = " ".join(answer.split())[:120].replace("|", "/")
            lines.append(f"| {qid} | {mark} | {'✅' if tool_ok else '❌'} | {tools} | {latency:.1f} s | {short} |")

    path = REPORT_PATH.with_name(f"evaluation_results_{MODEL_SLUG}.md")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nRapport écrit dans {path}")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Évaluation de FinAgent")
    parser.add_argument("--agent", action="store_true", help="inclure l'agent de bout en bout (appels Groq)")
    parser.add_argument("--only", choices=["retrieval", "tools", "agent"], help="ne lancer qu'un niveau")
    parser.add_argument("--ids", help="ne lancer que ces questions, ex: Q05,Q06,Q09 (moins d'appels Groq)")
    parser.add_argument("--pause", type=float, default=6.0, help="pause entre deux questions de l'agent (s)")
    args = parser.parse_args()

    golden = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))
    if args.ids:
        wanted = {i.strip().upper() for i in args.ids.split(",")}
        golden = [g for g in golden if g["id"] in wanted]
    levels = [args.only] if args.only else ["retrieval", "tools"] + (["agent"] if args.agent else [])

    if "agent" in levels and not os.environ.get("GROQ_API_KEY"):
        sys.exit("GROQ_API_KEY manquant dans .env : impossible d'évaluer l'agent.")

    results = {}
    for level in levels:
        print(f"\n=== {level} ===")
        if level == "retrieval":
            results[level] = eval_retrieval(golden)
        elif level == "tools":
            results[level] = eval_tools()
        else:
            results[level] = eval_agent(golden, pause=args.pause)
        for name, value in results[level]["metrics"].items():
            print(f"  {name:22s} {value:.3f}")

    write_report(golden, results)


if __name__ == "__main__":
    main()
