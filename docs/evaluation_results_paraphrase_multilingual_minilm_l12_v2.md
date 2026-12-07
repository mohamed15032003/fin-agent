# Résultats d'évaluation de FinAgent

_Généré le 2026-12-07 11:14 par `python -m src.evaluation.eval_qa`, sur 20 questions de référence (`src/evaluation/golden_set.json`)._

Modèle d'embeddings : `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (collection `financial_reports_paraphrase_multilingual_minilm_l12_v2`).

## Synthèse

| Niveau | Métrique | Score |
|---|---|---|
| retrieval | hit@1 | 35 % |
| retrieval | hit@3 | 70 % |
| retrieval | hit@5 | 75 % |
| retrieval | MRR | 0.50 |
| tools | tools_accuracy | 100 % |
| agent | answer_accuracy | 40 % |
| agent | tool_choice_accuracy | 55 % |
| agent | mean_latency_s | 23.30 s |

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

| ID | Réponse correcte | Bon outil | Outils appelés | Latence |
|---|---|---|---|---|
| Q01 | ✅ | ✅ | get_context | 3.6 s |
| Q02 | ✅ | ✅ | get_context | 20.0 s |
| Q03 | ✅ | ✅ | get_context | 17.9 s |
| Q04 | ✅ | ✅ | get_context | 30.9 s |
| Q05 | ❌ | ❌ | - | 23.1 s |
| Q06 | ❌ | ❌ | - | 87.7 s |
| Q07 | ✅ | ✅ | get_context | 1.4 s |
| Q08 | ✅ | ✅ | get_context | 3.2 s |
| Q09 | ❌ | ❌ | - | 57.1 s |
| Q10 | ❌ | ✅ | get_context | 12.3 s |
| Q11 | ❌ | ❌ | - | 20.1 s |
| Q12 | ❌ | ❌ | - | 43.4 s |
| Q13 | ❌ | ✅ | get_context, get_context | 11.6 s |
| Q14 | ❌ | ❌ | - | 4.3 s |
| Q15 | ✅ | ✅ | get_context | 13.8 s |
| Q16 | ❌ | ✅ | get_context | 6.6 s |
| Q17 | ❌ | ❌ | - | 65.1 s |
| Q18 | ❌ | ❌ | - | 16.5 s |
| Q19 | ❌ | ❌ | - | 20.8 s |
| Q20 | ✅ | ✅ | summarize_risks | 6.6 s |
