# Résultats d'évaluation de FinAgent

_Généré le 2026-12-07 10:23 par `python -m src.evaluation.eval_qa`, sur 20 questions de référence (`src/evaluation/golden_set.json`)._

## Synthèse

| Niveau | Métrique | Score |
|---|---|---|
| retrieval | hit@1 | 20 % |
| retrieval | hit@3 | 35 % |
| retrieval | hit@5 | 40 % |
| retrieval | MRR | 0.27 |
| tools | tools_accuracy | 88 % |

## Retrieval (top-5, filtré par entreprise)

| ID | Question | Rang du bon passage | Pages retrouvées | Pages attendues |
|---|---|---|---|---|
| Q01 | Quel est le résultat net de Délice Holding pour l'exercice 2024 ? | 1 | p.18, p.22, p.18, p.23, p.16 | 2, 3, 4, 10, 11, 18 |
| Q02 | Quel est le total des produits d'exploitation de Délice Holding en 2024 ? | ❌ absent | p.18, p.17, p.22, p.23, p.18 | 3 |
| Q03 | Combien Délice Holding a-t-elle perçu de dividendes en 2024 ? | ❌ absent | p.22, p.23, p.17, p.16, p.16 | 3, 13 |
| Q04 | Quel est le montant des management fees de Délice Holding en 2024 ? | ❌ absent | p.18, p.18, p.22, p.25, p.17 | 3, 13 |
| Q05 | À combien s'élèvent les capitaux propres avant affectation de Délice Holding au 31/12/2024 ? | 4 | p.22, p.16, p.16, p.11, p.23 | 2, 10, 11 |
| Q06 | Quel est le total des actifs de Délice Holding au 31 décembre 2024 ? | 3 | p.17, p.22, p.18, p.16, p.18 | 2, 18 |
| Q07 | Quel est le capital social de Délice Holding ? | ❌ absent | p.5, p.1, p.18, p.22, p.5 | 2, 10, 11 |
| Q08 | Quelle est la valeur des immobilisations financières de Délice Holding en 2024 ? | 1 | p.18, p.18, p.18, p.19, p.6 | 2, 7, 18 |
| Q09 | Quel est le montant de la trésorerie de Délice Holding à la clôture de l'exercice 2024 ? | ❌ absent | p.22, p.16, p.18, p.17, p.16 | 2, 4, 9 |
| Q10 | Quel montant de dividendes Délice Holding a-t-elle distribué en 2024 (flux de financement) ? | ❌ absent | p.22, p.17, p.16, p.18, p.16 | 4, 11 |
| Q11 | Quel est le solde des placements financiers de Délice Holding au 31/12/2024 ? | ❌ absent | p.18, p.18, p.1, p.16, p.25 | 2, 9 |
| Q12 | Quel était le résultat net de Délice Holding en 2023 ? | ❌ absent | p.22, p.18, p.18, p.1, p.23 | 2, 3, 4, 10, 11 |
| Q13 | Quelles sont les charges de personnel de Délice Holding en 2024 ? | ❌ absent | p.18, p.25, p.22, p.18, p.22 | 3, 14 |
| Q14 | Quel est le résultat par action de Délice Holding en 2024 ? | ❌ absent | p.22, p.18, p.18, p.16, p.23 | 10 |
| Q15 | Quand la société Délice Holding a-t-elle été constituée ? | 3 | p.18, p.1, p.5, p.18, p.25 | 5 |
| Q16 | Selon quel référentiel comptable les états financiers de Délice Holding sont-ils établis ? | ❌ absent | p.18, p.18, p.19, p.1, p.18 | 6 |
| Q17 | Quelle est la participation de Délice Holding dans la société STIAL (pourcentage de détention) ? | ❌ absent | p.18, p.1, p.22, p.18, p.19 | 7 |
| Q18 | Quel est le chiffre d'affaires 2025 de la Société Exemple SA ? | 1 | p.1, p.2 | 1 |
| Q19 | Quelle est la dette financière nette de la Société Exemple SA ? | 2 | p.1, p.2 | 2 |
| Q20 | Quels sont les principaux facteurs de risque de la Société Exemple SA ? | 1 | p.2, p.1 | 2 |

## Outils déterministes

| Type | Entreprise | Élément | Attendu | Obtenu | OK |
|---|---|---|---|---|---|
| ratio | Délice Holding | Marge nette | 95.41 | 95.41 | ✅ |
| ratio | Délice Holding | ROE | 9.48 | 9.48 | ✅ |
| ratio | Délice Holding | Ratio de liquidité générale | 30.21 | None | ❌ |
| ratio | Société Exemple SA | Marge nette | 13.5 | 13.47 | ✅ |
| ratio | Société Exemple SA | ROE | 18.83 | 18.83 | ✅ |
| ratio | Société Exemple SA | Ratio d'endettement | 0.39 | 0.39 | ✅ |
| incohérence | Société Exemple SA | Chiffre d'affaires | signale « Chiffre d'affaires » | signalé | ✅ |
| incohérence | Délice Holding | - | aucune | aucune | ✅ |
