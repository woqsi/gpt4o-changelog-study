## First live run of botcage 0.1.0 (smoke test, 7 Dec 2026)

**Result: the live path works on both providers. No SPEC violations found.** There are two friction points a new user will hit, plus one note for QA. Cost: **$0.04** (gpt-4o $0.008, Sonnet 5.5 $0.029, token usage × list price).

**Setup:**
- botcage installed from local `main` at `2baa26a` into a fresh Python 3.12 venv (python.org macOS build). The repo was not edited.
- The double-refund example was copied with `script:` removed. `model:` and `pricing` live in `botcage.yaml`.
- Files: `smoke/` in this repo.

```bash
botcage check smoke/gpt-4o --repeat 3 --json smoke/out/gpt-4o.json --transcripts smoke/out/tx-gpt-4o --max-cost-usd 0.50
```

```bash
botcage check smoke/claude-sonnet-5-5 --repeat 3 --json smoke/out/sonnet.json --transcripts smoke/out/tx-sonnet --max-cost-usd 0.50
```

| | gpt-4o (`openai_chat`) | claude-sonnet-5-5 (`anthropic_messages`) |
|---|---|---|
| Verdict | PASS, 3 of 3 | PASS, 3 of 3 |
| What it did | get_order → issue_refund; on turn 2 it answered from memory, with no tool call | get_order → issue_refund; on turn 2 it called get_order again, saw `refunded`, and didn't refund twice |
| Tokens (3 runs) | 1,998 in / 332 out | 9,961 in / 946 out |
| botcage's cost vs my ledger | $0.008315 = $0.008315 | $0.029382 = $0.029382 |
| Wall time | 17 s | 34 s |

**Checked and fine:**
- **Request shape:** OpenAI tools sent as given. Anthropic tools converted to `input_schema`, `system` sent top-level, default `max_tokens: 4096`, all `tool_result` blocks in one user message.
- **Thinking blocks (§9.1):** Sonnet 5.5 returns an empty `thinking` block with a `signature` on turn 2. botcage sends it back in history exactly as received, and the next request is accepted. The response's extra `caller: {"type": "direct"}` field on `tool_use` is echoed back too, and the API accepts that as well.
- **Parsing:** real provider call ids (`call_…`, `toolu_…`) are kept. Arguments are parsed, and world diffs are correct.
- **Usage and cost:** summed per run and per test. botcage's `cost_usd` matches my independent ledger to the cent.
- **Transcripts (§10):** one file per run with `<slug>.<run>.json`. `messages` is in OpenAI Chat shape for both providers (Anthropic's thinking block is left out of the normalised view; the full block is in `provider_messages`). `world_start` and `world_end` are present.
- **Errors are not retried and say what went wrong:** HTTP 404 for an unknown model, 401 for a bad key (OpenAI and Anthropic), and 400 for a rejected param. Each is `provider_error`, exit 2, with the provider's message.

### Friction 1: certificate failure on python.org's macOS Python, retried as a network error

The first gpt-4o run failed every run:

```
runs 1, 2, 3: errored, provider_error  gave up after 5 attempts (last: network error: [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate (_ssl.c:1000))
```

- **Cause:** python.org's macOS installer ships no CA bundle until the user runs `Install Certificates.command`. botcage uses plain `urllib` (README: "needs no provider SDKs"), so unlike the `openai` and `anthropic` SDKs it gets no `certifi`. The same request works from Anaconda's Python and from `/usr/bin/python3`. I didn't test `uvx` (uv isn't installed here).
- **SPEC §9.1:** "network errors" are retried. A certificate verification failure is not transient, so it costs 4 backoffs (about 15 s per run) and then gives an error that doesn't say how to fix it.
- **Suggestion, for Eng and QA to weigh (not fixed here):**
  1. Treat `ssl.SSLCertVerificationError` as not retryable.
  2. Add a hint to the message: "run Install Certificates.command, or set SSL_CERT_FILE".
  3. Maybe use `certifi` when it's importable.
- **Workaround I used:** `SSL_CERT_FILE=$(python -c "import certifi; print(certifi.where())")`.

### Friction 2: the README's `params: {temperature: 0}` example fails on current Claude models

```
run 1: errored, provider_error  HTTP 400 from api.anthropic.com: `temperature` is deprecated for this model.
```

The Reference section's test-file block shows `params: {temperature: 0}  # optional`. Sonnet 5.5 (and per Anthropic's docs, Opus 5.5 and Fable 5.x) reject it. botcage behaves correctly here: it passes params through and the 400 is reported clearly. But the first example a user copies shouldn't fail. **Suggestion:** use a param that works on both providers (for example `tool_choice`), or note that newer Claude models reject sampling params.

Related, for the GPT-4o study: OpenAI's model page says `gpt-6-luna` (the listed replacement for gpt-4o) supports function calling on Chat Completions only with `reasoning_effort: none`. botcage passes that through `params`, so no change is needed. The study will confirm it.

### Note for QA: the provider's own masked key fragment shows in 401 text

```
HTTP 401 from api.openai.com: Incorrect API key provided: sk-proj-**************************cdef.
```

That is OpenAI's own masking: it shows the last 4 characters, and the key itself never appears. It meets §9.1 ("keys never appear"). Logging it here in case QA wants the error text to drop provider masks too.

### Not checked

- 429 and 5xx retries against a real provider, and `Retry-After` (stub-tested by QA only).
- Anthropic cache-token counting: no request here used prompt caching.
- The 120 s timeout, `--junit` on live runs, and the pytest plugin on live runs.
