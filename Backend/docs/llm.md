# LLM and the AI Overview

The model **only words finished statistics**. It has no tools, fetches nothing and calculates nothing.

## 1. Flow

```mermaid
flowchart TD
    A[Statistics are final] --> B{Kill switch on?}
    B -- "disabled" --> S1[skipped: ADMIN_DISABLED]
    B --> C{Request wants it?}
    C -- no --> S2[skipped]
    C --> D{Model available?}
    D -- no --> U[unavailable]
    D --> E[One prompt for all views]
    E --> F{Both sections present?}
    F -- no --> G[Ask view by view]
    F -- yes --> H[Remove markdown, check figures]
    G --> H
    H --> I[generated]
    E -. error .-> X[failed]
```

| `status` | Meaning | Screen |
| --- | --- | --- |
| `generated` | Text written | Shown |
| `unavailable` | Ollama unreachable or model not installed | Statistics, with the reason |
| `failed` | The model errored, timed out or answered badly | Statistics, with the reason |
| `skipped` | Switched off | Statistics only |

The model is checked only after the statistics exist, so it can never block a result.

## 2. Kill switch

`APP_AI_OVERVIEW_ENABLED=false` means Ollama is never contacted: not to list models, not to write. The model list is empty with `ai_overview_enabled: false`, and the screen shows "Admin Disabled".

Where it is enforced:

| Layer | Check |
| --- | --- |
| `generate_ai_overview` | Returns `skipped` before anything else, whatever the request says |
| `list_available_models` | Returns an empty list without contacting Ollama |
| `build_ollama_client` | The only way to create a client; refuses when disabled |

The setting is read at startup, so restart after changing it. An unrecognised value such as a typo counts as false. A test puts a listener where Ollama would be and confirms nothing connects.

## 3. Choosing a model

| Item | Detail |
| --- | --- |
| Default | `APP_DEFAULT_MODEL`, else `qwen2.5:1.5b` |
| List | Every installed Ollama model that can generate text (older servers that report no abilities: all models) |
| Request | May name any installed model |
| Location | `OLLAMA_HOST`, default `http://127.0.0.1:11434` |
| Provider | Ollama only. Another would be a new `ModelPipeline` in `model_pipelines.py`. |

## 4. What is sent

1. **System message:** fixed rules. Use only the given numbers, never calculate or predict, no advice, plain text, short.
2. **User message:** the feature's template filled with that run's figures, plus a request for one section per view under markers such as `[ORIGINAL]` and `[RETAIL]`.

No raw price series, user identity or buying signal is sent.

## 5. Templates

One per feature in `services/<feature>/prompt_templates/`. Edit and restart.

| Syntax | Meaning |
| --- | --- |
| `{path.to.value}` | Fill a value |
| `{path\|format}` | `rupees`, `dollars`, `number`, `integer`, `percent`, `signed_percent`, `trimmed_percent`, `grams`, `date`, `yes_no`, `text` |
| `[[sentence with {x}]]` | Dropped when a value is missing |
| `{{each path.list}} ... {{end}}` | Repeat per item (`item.` inside) |

A template naming a value that does not exist is an error, caught by tests.

## 6. Model settings

| Setting | Default | Why it matters |
| --- | --- | --- |
| Temperature | 0.2 | Keeps text close to the numbers |
| Context window | 8192 | Always sent: Ollama silently cuts a prompt that does not fit its own default |
| Answer limit | 800 tokens | Stops a rambling model |
| Timeout | 300 s | Keep below the frontend's 15 minute wait |
| Keep alive | 30m | Avoids reloading the model |

A prompt estimated above 4000 tokens is logged as a warning.

## 7. After the answer

- Reasoning blocks, markdown, headings, bullets, tables and emoji are removed.
- Every number in the text is compared with the statistics, allowing rounding (0.6%). Unmatched figures are recorded in `grounding.unverified_figures` and logged. The text is still shown, so **treat it as a summary and check the numbers**.
