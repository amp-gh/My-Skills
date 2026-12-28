---
name: model-verifier
description: Check suspected model substitution or silent downgrades on an OpenAI-compatible API against an exact local agent reference. Use for проверить API на подмену модели, сверить GPT с Codex, сравнить Gemini с Antigravity, or model authenticity checks. Exclude ordinary coding, connectivity and price comparisons.
---

# Model Verifier

Use the bundled Python 3 script. Work from a neutral directory. Only test an endpoint the user can use and has asked to evaluate. Use synthetic tasks alone. Never send project files, previous conversations, authentication files or one service's responses to another.

## Select the source

Run without arguments for inventory, or pass a model to consult only its relevant catalog. A catalog entry is a candidate until all reference calls succeed.

- GPT, Codex and OpenAI reasoning models require the exact visible model in Codex CLI with ChatGPT login. If missing, only the fixed official OpenAI API may substitute with a dedicated, separately authorized key. A failed run stops. Do not retry on a paid source silently.
- Gemini requires the exact Antigravity CLI slug from `agy models`, including effort. No Gemini CLI or proxy fallback. For aliases request the advertised mapping if unknown.
- Other models use only OpenCode's `openrouter/` or `tokenrouter/` entries, in that order. Treat these as routed comparisons with unverified upstream identity. Check the configured provider and target are independent. If the user requires first-party service for these models, stop.
- No closest-version guesses. Use `--claim` only for an explicitly established alias. Never reclassify GPT or Gemini as another family or silently substitute an effort level.

## Run

```sh
verifier="$HOME/.agents/skills/model-verifier/scripts/verify.py"
python3 "$verifier"
python3 "$verifier" --model MODEL_ID --url https://provider.example/v1
```

Show the planned reference and request budget. If the user authorized that comparison and the source is appropriate, repeat the plan with `--run --expect REFERENCE` using the exact planned reference. Use the same model and URL. Inspect any change of reference before spending. A live run uses three agent turns or official calls and three target calls. Agents can use subscription quota and additional internal requests. Stop on failure or missing consent for a separate paid fallback.

Read the target credential from `MODEL_VERIFIER_KEY`. Only provide `MODEL_VERIFIER_OPENAI_KEY` for explicitly authorized official fallback. Never request keys in chat, command arguments, code, logs or Git. Use separate credentials. The target must support Chat Completions with Bearer auth. HTTP is for loopback fixtures only. Pass no URL credentials, fragments or query parameters.

Optional `--cache-dir` reuses reference answers for up to 24 hours in a private, untracked project directory. Keep it separate per account. Omit for fresh checks. Never cache target answers. Keep reports out of the global skill directory.

## Interpret

Report the selected source and model, cache use, stable item count, agreements, differences and limitations in the user's language. Count only items constant across three rounds with rotated order on both sides. The 16 items include subjective coding choices and objective tasks. Fewer than ten stable items is inconclusive. Four or more stable disagreements warrant checking routing, effort and prompts. These are screening heuristics without statistical calibration. Never convert agreement into a probability of identity.

A CLI wraps the model with instructions and defaults. Neither identical answers nor divergent answers establish model provenance. A router label, an API model field or self-identification cannot establish it either. State that substitution is unproven. Treat timeouts, missing models, refusals, malformed responses and rate limits as incomplete measurements. Do not retry automatically.
