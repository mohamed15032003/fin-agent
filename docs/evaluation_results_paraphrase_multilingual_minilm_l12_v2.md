# Résultats d'évaluation de FinAgent

_Généré le 2026-12-07 12:33 par `python -m src.evaluation.eval_qa`, sur 1 questions de référence (`src/evaluation/golden_set.json`)._

Modèle d'embeddings : `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (collection `financial_reports_paraphrase_multilingual_minilm_l12_v2`).
Modèle LLM (agent) : `openai/gpt-oss-20b`.

## Synthèse

| Niveau | Métrique | Score |
|---|---|---|
| agent | api_errors | 0 % |
| agent | answer_accuracy_when_answered | 0 % |
| agent | answer_accuracy | 0 % |
| agent | tool_choice_accuracy | 100 % |
| agent | mean_latency_s | 52.13 s |

## Agent de bout en bout (Groq)

| ID | Réponse correcte | Bon outil | Outils appelés | Latence | Réponse (début) |
|---|---|---|---|---|---|
| Q06 | ❌ | ✅ | get_context, get_context, get_context | 52.1 s | Je n’ai pas trouvé dans les passages récupérés le montant du total des actifs de Délice Holding au 31 décembre 2024. Je  |
