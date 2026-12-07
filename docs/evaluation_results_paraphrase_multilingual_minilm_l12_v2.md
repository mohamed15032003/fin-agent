# Résultats d'évaluation de FinAgent

_Généré le 2026-12-07 12:52 par `python -m src.evaluation.eval_qa`, sur 22 questions de référence (`src/evaluation/golden_set.json`)._

Modèle d'embeddings : `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (collection `financial_reports_paraphrase_multilingual_minilm_l12_v2`).
Modèle LLM (agent) : `openai/gpt-oss-20b`.

## Synthèse

| Niveau | Métrique | Score |
|---|---|---|
| retrieval | hit@1 | 35 % |
| retrieval | hit@3 | 70 % |
| retrieval | hit@5 | 75 % |
| retrieval | MRR | 0.50 |
| tools | tools_accuracy | 100 % |
| agent | api_errors | 0 % |
| agent | answer_accuracy_when_answered | 45 % |
| agent | answer_accuracy | 45 % |
| agent | tool_choice_accuracy | 64 % |
| agent | mean_latency_s | 15.82 s |

## Retrieval (top-5, filtré par entreprise)

| ID | Question | Rang du bon passage | Pages retrouvées | Pages attendues |
|---|---|---|---|---|
| Q01 | Quel est le résultat net de Délice Holding pour l'exercice 2024 ? | 1 | p.18, p.7, p.11, p.17, p.22 | 2, 3, 4, 10, 11, 18 |
| Q02 | Quel est le total des produits d'exploitation de Délice Holding en 2024 ? | ❌ absent | p.22, p.18, p.16, p.17, p.4 | 3 |
| Q03 | Combien Délice Holding a-t-elle perçu de dividendes en 2024 ? | ❌ absent | p.17, p.11, p.18, p.16, p.23 | 3, 13 |
| Q04 | Quel est le montant des management fees de Délice Holding en 2024 ? | 2 | p.22, p.3, p.17, p.16, p.17 | 3, 13 |
| Q05 | À combien s'élèvent les capitaux propres avant affectation de Délice Holding au 31/12/2024 ? | 3 | p.18, p.18, p.10, p.11, p.17 | 2, 10, 11 |
| Q06 | Quel est le total des actifs de Délice Holding au 31 décembre 2024 ? | 1 | p.18, p.7, p.18, p.11, p.17 | 2, 18 |
| Q07 | Quel est le capital social de Délice Holding ? | 3 | p.5, p.5, p.11, p.17, p.18 | 2, 10, 11 |
| Q08 | Quelle est la valeur des immobilisations financières de Délice Holding en 2024 ? | 1 | p.18, p.18, p.17, p.7, p.4 | 2, 7, 18 |
| Q09 | Quel est le montant de la trésorerie de Délice Holding à la clôture de l'exercice 2024 ? | 3 | p.10, p.12, p.9, p.14, p.18 | 2, 4, 9 |
| Q10 | Quel montant de dividendes Délice Holding a-t-elle distribué en 2024 (flux de financement) ? | 3 | p.17, p.18, p.11, p.23, p.18 | 4, 11 |
| Q11 | Quel est le solde des placements financiers de Délice Holding au 31/12/2024 ? | 4 | p.18, p.7, p.16, p.9, p.18 | 2, 9 |
| Q12 | Quel était le résultat net de Délice Holding en 2023 ? | 2 | p.18, p.11, p.17, p.22, p.18 | 2, 3, 4, 10, 11 |
| Q13 | Quelles sont les charges de personnel de Délice Holding en 2024 ? | ❌ absent | p.22, p.24, p.18, p.17, p.24 | 3, 14 |
| Q14 | Quel est le résultat par action de Délice Holding en 2024 ? | ❌ absent | p.18, p.1, p.7, p.17, p.22 | 10 |
| Q15 | Quand la société Délice Holding a-t-elle été constituée ? | 1 | p.5, p.17, p.22, p.18, p.18 | 5 |
| Q16 | Selon quel référentiel comptable les états financiers de Délice Holding sont-ils établis ? | 1 | p.6, p.18, p.18, p.19, p.20 | 6 |
| Q17 | Quelle est la participation de Délice Holding dans la société STIAL (pourcentage de détention) ? | ❌ absent | p.17, p.5, p.18, p.20, p.1 | 7 |
| Q18 | Quel est le chiffre d'affaires 2025 de la Société Exemple SA ? | 1 | p.1, p.2 | 1 |
| Q19 | Quelle est la dette financière nette de la Société Exemple SA ? | 2 | p.1, p.2 | 2 |
| Q20 | Quels sont les principaux facteurs de risque de la Société Exemple SA ? | 1 | p.2, p.1 | 2 |

## Outils déterministes

| Type | Entreprise | Élément | Attendu | Obtenu | OK |
|---|---|---|---|---|---|
| ratio | Délice Holding | Marge nette | 95.41 | 95.41 | ✅ |
| ratio | Délice Holding | ROE | 9.48 | 9.48 | ✅ |
| ratio | Délice Holding | Ratio de liquidité générale | 30.21 | 30.21 | ✅ |
| ratio | Société Exemple SA | Marge nette | 13.5 | 13.5 | ✅ |
| ratio | Société Exemple SA | ROE | 18.83 | 18.83 | ✅ |
| ratio | Société Exemple SA | Ratio d'endettement | 0.39 | 0.39 | ✅ |
| incohérence | Société Exemple SA | Chiffre d'affaires | signale « Chiffre d'affaires » | signalé | ✅ |
| incohérence | Délice Holding | - | aucune | aucune | ✅ |

## Agent de bout en bout (Groq)

| ID | Réponse correcte | Bon outil | Outils appelés | Latence | Réponse (début) |
|---|---|---|---|---|---|
| Q01 | ✅ | ✅ | get_context | 1.6 s | Résultat net de Délice Holding pour l’exercice 2024 : **58 901 016 dinars** (page 4). |
| Q02 | ❌ | ✅ | get_context, get_context | 9.0 s | Je m’appelle **FinAgent**. Je suis un assistant spécialisé dans l’analyse des rapports financiers des sociétés cotées à  |
| Q03 | ✅ | ✅ | get_context | 18.0 s | **Délice Holding – Dividendes reçus en 2024** - Montant total des dividendes perçus : **58 382 497 dinars** (page 13 du  |
| Q04 | ❌ | ✅ | get_context | 9.4 s | Je suis FinAgent, un assistant spécialisé dans l’analyse des rapports financiers des sociétés cotées à la BVMT. Je peux  |
| Q05 | ❌ | ❌ | - | 1.1 s | Bonjour, je suis **FinAgent**, un assistant spécialisé dans l’analyse des rapports financiers des sociétés cotées à la B |
| Q06 | ❌ | ❌ | (limite d'appels atteinte) | 61.4 s | Je n'ai pas trouvé l'information de façon fiable dans les rapports indexés après plusieurs recherches. Reformule la ques |
| Q07 | ✅ | ✅ | get_context | 0.9 s | Je suis **FinAgent**, un assistant spécialisé dans l’analyse des rapports financiers des sociétés cotées à la Bourse de  |
| Q08 | ❌ | ✅ | get_context | 1.0 s | Je suis FinAgent, votre assistant spécialisé dans l’analyse des rapports financiers des sociétés cotées à la Bourse de T |
| Q09 | ❌ | ❌ | (limite d'appels atteinte) | 54.8 s | Je n'ai pas trouvé l'information de façon fiable dans les rapports indexés après plusieurs recherches. Reformule la ques |
| Q10 | ✅ | ✅ | get_context, get_context | 34.4 s | Je suis **FinAgent**, un assistant spécialisé dans l’analyse des rapports financiers des sociétés cotées à la BVMT. Je p |
| Q11 | ✅ | ✅ | get_context, get_context | 28.0 s | Je suis **FinAgent**, votre assistant spécialisé dans l’analyse des rapports financiers des sociétés cotées à la BVMT. M |
| Q12 | ✅ | ✅ | get_context, get_context, get_context | 59.4 s | Je m’appelle **FinAgent**. Je suis un assistant spécialisé dans l’analyse des rapports financiers des sociétés cotées à  |
| Q13 | ❌ | ✅ | get_context, get_context, get_context | 46.4 s | Je suis FinAgent, l’assistant d’analyse de rapports financiers. Je peux répondre à des questions sur les chiffres des ra |
| Q14 | ❌ | ❌ | - | 0.7 s | Bonjour, je suis **FinAgent**, un assistant d’analyse de rapports financiers. Mon rôle est de répondre à des questions s |
| Q15 | ❌ | ❌ | - | 0.7 s | Je suis FinAgent, un assistant spécialisé dans l’analyse des rapports financiers des sociétés cotées à la Bourse de Tuni |
| Q16 | ❌ | ❌ | (limite d'appels atteinte) | 16.4 s | Je n'ai pas trouvé l'information de façon fiable dans les rapports indexés après plusieurs recherches. Reformule la ques |
| Q17 | ✅ | ✅ | get_context | 1.6 s | **FinAgent** Je suis FinAgent, un assistant spécialisé dans l’analyse des rapports financiers des sociétés cotées à la B |
| Q18 | ❌ | ❌ | - | 0.4 s | Bonjour, je suis **FinAgent**, un assistant d’analyse de rapports financiers. Mon rôle est de répondre à vos questions s |
| Q19 | ✅ | ✅ | get_context | 1.0 s | La dette financière nette de la Société Exemple SA est de **12,7 millions de dinars** (voir page 2 du rapport financier  |
| Q20 | ❌ | ❌ | - | 0.4 s | Bonjour, je suis FinAgent, votre assistant d’analyse de rapports financiers. Mon rôle est de répondre à des questions su |
| Q21 | ✅ | ✅ | - | 1.0 s | Je suis FinAgent, un assistant d’analyse de rapports financiers. Mon rôle est de répondre à des questions sur les chiffr |
| Q22 | ✅ | ✅ | - | 0.4 s | Bonjour, je suis FinAgent, votre assistant d'analyse de rapports financiers. Je peux répondre à des questions sur les ch |
