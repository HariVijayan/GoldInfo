# LLM

The model only summarizes finished statistics. It never fetches data, calls tools or calculates.

## Flow

`services` call `core/llm/ai_overview_service.generate_ai_overview`, which:

1. returns `skipped` if the administrator or the request turned the overview off (no model is checked),
2. checks the model through `llm_gateway.py`, the only door to it,
3. sends one prompt covering all views, and asks view by view if the answer is incomplete,
4. strips markdown from the answer (`overview_text.py`),
5. logs any figure that does not match the statistics.

`ai_overview.status` is `generated`, `unavailable`, `failed` or `skipped`. A model problem never fails the request.

## Kill switch

`APP_AI_OVERVIEW_ENABLED=false` stops all contact with Ollama. Responses carry `skipped` with reason `ADMIN_DISABLED`, the model list is empty, and the app shows "Admin Disabled".

## Prompts

Each feature has a text template in `services/<feature>/prompt_templates/`. Numbers are rounded, then filled in by `overview_prompts.py`, so the model reads sentences and not raw data. Edit a template and restart.

Syntax: `{path.to.value|format}` (`rupees dollars number integer percent signed_percent trimmed_percent grams date yes_no text`), `[[optional sentence {x}]]` (dropped when a value is missing) and `{{each path.to.list}} ... {{end}}`.

## Model settings

The context window is always sent (`APP_MODEL_CONTEXT_TOKENS`), because Ollama silently cuts a prompt that does not fit its small default. Answer length is capped. A prompt estimated over 4000 tokens is logged as a warning. `OLLAMA_HOST` sets where Ollama runs. Only Ollama is supported; see `model_pipelines.py` to add a provider.
