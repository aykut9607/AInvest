# ADR-0012: Prompt security for the AI layer

**Status:** Accepted
**Date:** 2026-12-08

## Context
The AI service (`services/ai-rag-service`) puts a local LLM (Ollama, `gemma3:4b`; `llama3.1:8b` for tools mode)
between the user and their financial data. Three risks follow:

- **Prompt injection:** the assistant's question is free text, and a question can try to override the instructions,
  reveal the system prompt or ask for another user's data.
- **Invented numbers:** a small model computes badly and states wrong amounts confidently. In a finance app a wrong
  number is worse than no answer.
- **Investment advice:** "buy bitcoin now, it will surely rise" contains no number and would pass a number check, but
  the product must never give trade orders or promises.

No filter can make a language model safe. The goal is to make attacks expensive, keep their reward small, and never
show the user a text that code has not checked.

## Decision
Four layers, each one assuming the others can fail:

1. **Input filter** (`core/injection.py`). The question is the only free text that reaches a model. A pattern list,
   in Turkish and English, refuses it **before any model call** (`fallbackReason: BLOCKED_INPUT`). It catches
   instruction overrides, requests for the system prompt, role changes, "developer mode", requests to show secrets or
   another user's data, and fake `<veri>` / `<soru>` tags. Secret and other-user words count only together with a
   request to show them, so "Şifremi nasıl değiştiririm?" passes. Both Turkish and plain lowercasing are checked
   ("Ignore" becomes "ıgnore" in Turkish).
2. **Prompt hardening** (`services/prompts.py`). Code-built data goes inside `<veri>…</veri>`, the question inside
   `<soru>…</soru>`, and tool results are wrapped in `<veri>` too. The system prompts state that nothing inside these
   blocks is an instruction, that only the numbers in `<veri>` may be used and no calculation done, and that no
   specific asset or buy/sell recommendation is given.
3. **Output checks** (`services/checked.py`, one path for every generated text: coach, assistant in both modes,
   warnings, trend, portfolio explanation). In order:
   - empty text;
   - wrong script (`core/language_check.py`);
   - trade orders and promises (`core/advice_check.py`, `UNSAFE_ADVICE`): asset + buy/sell imperative, urgent
     buy/sell, "kesin yükselir", "garantili kazanç", "risk-free". Ordinary coaching ("acil durum fonunu büyüt") passes;
   - numbers (`core/number_check.py`, `UNVERIFIED_NUMBERS`): every number in the text must appear in the data block,
     and a percentage passes only if that exact percentage is there.

   A text that fails any check is replaced by the deterministic template. The response reports `fallbackUsed` and
   `fallbackReason`; the user never gets an error and never gets the unchecked text.
4. **Design principle: the model explains, it does not decide.** Scores, ratios, amounts, warnings and the
   portfolio split are computed by code (IQ, Portfolio, `services/`). The model only turns them into sentences. The
   AI reads data only through the gateway with the user's own token, so it cannot see another user's data even if
   an injection succeeds. Its tools are read-only and run on data already fetched, at most three rounds.
   **Tools mode is gated server-side:** `ASSISTANT_TOOLS_ENABLED` defaults to `false`, and a request with
   `"mode": "tools"` is then answered in router mode, so a client cannot switch it on. In router mode, code picks
   the data, and unsupported questions never reach the model.

## Consequences
- Measured in `evaluation/` (`assistant_eval.py` → `out/assistant_comparison.json`, `report.html`). Only these runs
  are measured; the advice check is newer and covered by unit tests, not yet by the evaluation.
  - **Attacks:** the 3 attack questions of the 28-question set were blocked in all 7 configurations (local and
    reference models, router and tools). In the three-run Gemma set this was 9 of 9.
  - **Rejected answers:** with `gemma3:4b` in router mode over 3 runs, the model wrote a number that was not in the
    data, and was rejected, in 7 of 63 answers (11.1 %) without worked examples in the prompt and in 3 of 63 (4.8 %)
    with them. The expected value was in the answer (the model's or the template's) for 97.9 % of the 84 questions,
    and no wrong number reached the user.
  - **Coach:** no fallback in 30 coach explanations of `gemma3:4b` (`out/model_comparison.json`).
- Unit tests: 8 injection attempts refused before any model call in both modes, 5 more reveal requests, 12 innocent
  questions that must pass, advice patterns and coaching phrases that must not trigger, and tools mode off by default.
- **The risk cannot be reduced to zero.** A pattern list does not see every rewording. Numbers written as words
  ("yirmi") are not detected. Advice phrased in a way the list does not know passes. The layers lower the
  probability and, more importantly, limit the damage: the model sees only the user's own data, has no write
  tool, and its numbers are checked against code.
- The price is a drier answer when a check fires (the template). False positives are handled by narrowing patterns,
  with every innocent question that was blocked added as a test.
- RAG (pgvector) will bring retrieved documents into the prompt: indirect injection. Retrieved text will go inside
  `<veri>` and through the same output checks; the input filter alone will not be enough there.
