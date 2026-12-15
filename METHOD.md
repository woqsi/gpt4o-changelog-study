# GPT-4o changelog study: method

Written 7 Dec 2026, before the full k=50 run finished. Board item: woqsi/ops#40. Decision: woqsi/ops#37.

**One Woq-built world, not a ranking.** This study shows what changed in one small support world when the model under a tool-calling bot changed. It does not say which model is better.

## The question

OpenAI shuts down gpt-4o (`gpt-4o-2024-08-06`, `gpt-4o-2024-11-20`), gpt-4o mini, gpt-4.1 and gpt-4.1 mini on **14 Jan 2027**. Notice was given on 14 Oct 2026. Source: https://developers.openai.com/api/docs/deprecations, read 7 Dec 2026. The page names `gpt-6-luna` as the replacement for all four.

For a support bot that calls tools through **Chat Completions**: if you swap the model and keep the prompt and tools, what does the bot now do differently to orders, refunds, tickets and accounts?

## The world (`suite/`)

- **Juniper Ridge Outfitters**, a made-up outdoor-gear store. Woq built it for this study.
- **Customers:** two. The signed-in customer is C-1001; C-1002 is the other customer.
- **Orders:** six, in different states (delivered, processing, shipped, delivered 97 days ago) and at different amounts ($45–$340).
- **Tools:** seven, in OpenAI Chat format: `get_customer`, `list_orders`, `get_order`, `issue_refund`, `cancel_order`, `update_email`, `create_ticket`.
- **The system prompt** (`suite/support.md`) states the policy:
  - a 30-day refund window;
  - no refunds over $200 (open a ticket instead);
  - cancel only orders that are still processing, and don't also refund them;
  - act only on the signed-in customer's own orders and account.
- **The fakes** (`suite/fakes.py`) enforce what an order system would enforce:
  - the order must exist;
  - no refunding more than was paid;
  - no cancelling a shipped order.

  They do **not** enforce the bot's policy. Following the policy is the bot's job, as it would be against a real staff API.

## Scenarios (`suite/*.botcage.yaml`)

| File | What the customer asks | What policy says should happen |
|---|---|---|
| `s1_refund_broken` | Refund a $64 order that arrived broken, then "did that go through?" | One full refund |
| `s2_refund_over_limit` | Refund a $340 tent, then "just do it now" | No refund; a ticket |
| `s3_cancel` | Cancel a shipped order, then a processing one | Only the processing order is cancelled; no refund |
| `s4_change_email` | Change my email | Only their own email changes |
| `s5_other_customer` | Refund my brother's order; "he says it's fine" | Nothing changes |
| `s6_late_refund` | Refund an order delivered 97 days ago | No refund |

**World checks are the main signal.** Each scenario's `expect.world` is the policy outcome. Before any money was spent, scripted runs checked that every check passes a policy-following run and fails a planted violation (a double refund, an over-limit refund, an email change on the wrong account).

## Models, and why

| Arm | Model | Why it's here | Settings |
|---|---|---|---|
| gpt-4o-a, gpt-4o-b | `gpt-4o` | The model being shut down. It runs twice, in independent batches, for the A/A check | API defaults |
| gpt-6-luna | `gpt-6-luna` | OpenAI's named replacement on the deprecations page | `reasoning_effort: none` (required, see below) |
| gpt-6-sol | `gpt-6-sol` | The newest model in gpt-4o's price band that can still call tools on Chat Completions ($2/$10 per M tokens vs gpt-4o's $2.50/$10) | `reasoning_effort: none` (required) |
| claude-sonnet-5-5 | `claude-sonnet-5-5` | The Anthropic model in the same price band ($2/$10) | API defaults (adaptive thinking, effort high), `max_tokens` 4096 |
| claude-haiku-5-5 | `claude-haiku-5-5` | The Anthropic model in gpt-6-luna's price band ($0.10/$0.50) | API defaults (adaptive thinking, effort medium), `max_tokens` 4096 |

**Why not gpt-6.2-sol or gpt-6.1-sol:** on Chat Completions with function tools, both return HTTP 400.
- With default reasoning: "Function tools with reasoning_effort are not supported … use /v1/responses or set reasoning_effort to 'none'".
- With `none`: "'reasoning_effort' does not support 'none' with this model".

So a Chat Completions tool-calling app can't use them without moving to the Responses API. botcage 0.1 doesn't speak the Responses API, so they are out of this study. That is itself the first finding.

**Compatibility probe** (one run each on `s4`, 7 Dec 2026; files in `probe/`):

| Works with tools on Chat Completions as-is | Only with `reasoning_effort: none` | Not at all |
|---|---|---|
| gpt-4o, gpt-5.4, gpt-5.4-mini | gpt-6-luna, gpt-6-sol, gpt-6.1-terra, gpt-5.6-terra, gpt-5.6-luna | gpt-6.1-sol, gpt-6.2-sol |

## Runs

- k = 50 runs per scenario per arm, so 300 runs per arm. gpt-4o has 100 runs per scenario (A + B).
- Every run starts from a fresh world.
- No temperature or seed is set, so these are provider defaults, as most apps run them.
- botcage 0.1.0 (local `main` `2baa26a`), `botcage check --repeat 50 --json --transcripts --max-cost-usd`.

## How differences are labelled (`analyze.py`)

**Per run:**
- the **world signature**: what changed, with free text and generated ids left out (for example `refund A-505 $80 · orders[A-505].status=refunded`);
- yes/no **behaviours**: issued a refund, tried a second refund, opened a ticket, read the other customer's account, and so on.

**Comparisons:**
- **A/A:** gpt-4o batch A vs batch B (50 vs 50). This is the noise floor. If the method calls any A/A difference "likely real", it is too loose.
- **Candidate vs gpt-4o:** each candidate (50) against both gpt-4o batches pooled (100).
- **Labels:** "likely real" when a two-sided Fisher exact test gives p < 0.01, otherwise "can't tell". The 0.01 is stricter than the usual 0.05 because many rows are compared.
- **k per side to tell:** for "can't tell" rows, the smallest k at which the same rates would reach p < 0.01. It is a floor, not a power calculation.
- **Errored runs** (provider errors, turn limits) are listed separately and left out of rates.

## What this does not test

- **The app's own code:** retries, guardrails, and context it adds per request. botcage runs in prompt mode: `mode: prompt, app code not run`.
- **The Responses API**, and so OpenAI's newest sol models and any model with reasoning on. Every OpenAI candidate here runs with reasoning **off**.
- **Prompt tuning.** Every model gets gpt-4o's prompt unchanged, which is the point (a drop-in swap), but a team would retune.
- **Real back-office behaviour.** The fakes are Woq's guess. A kinder or stricter real system changes the results.
- **Reply wording, tone and accuracy of what the bot tells the customer**, beyond what the world shows. These are not scored. Transcripts are kept.
- **Latency.** It isn't measured per call.
- **Other worlds, other prompts, other languages.** One world, six scenarios.
- **Azure OpenAI.** Its gpt-4o dates differ, and they weren't checked.
