## First live compare (smoke test)

**Result: the live `compare` path works across providers. Labels, Holm, k needed, transcripts and cost all match the SPEC and my own ledger.** I found one contract deviation (the §10.1 counts, below) and three minor notes. Total cost **$0.07** over 3 live compares, booked in #40's ledger (`ledger.csv` in this repo).

**Setup:**
- botcage **0.2.0** from local `main` at `abc4990`, in a fresh Python 3.12 venv. The repo was not edited.
- The double-refund example was copied with `script:` removed and pricing in `botcage.yaml`.
- `SSL_CERT_FILE` points at certifi.
- Files: `compare-smoke/` in this repo.

```bash
botcage compare . --model openai_chat:gpt-4o --model anthropic_messages:claude-sonnet-5-5 --repeat 3 --max-cost-usd 1 --json out.json --markdown out.md --transcripts tx
```

Exit 0 in 45 s. stderr:

```
Plan: 1 test × 3 sides (A, B, A again) × 3 runs = 9 test runs, each a full conversation. Spend stops at $1.00 (--max-cost-usd).
spent $0.05 so far; at this rate the plan costs about $0.05.
```

**What both models did:** both refunded once, in 3 of 3 runs, so the world was the same. Sonnet re-checks the order on turn 2 (`get_order ×2`), and gpt-4o doesn't. All 4 call changes are labelled `can't tell`, with "about 5 runs per side could tell".

**Checked and fine:**

| Area | Result |
|---|---|
| Plan line (§2) | Exact wording, with "A, B, A again" and plurals |
| Cross-provider tools (0.1 §5) | B's transcripts are `anthropic_messages`, with tools as `{name, description, input_schema}`. A and A′ are `openai_chat`. Sonnet's thinking blocks round-trip, as in 0.1 |
| Labels and Holm (§5) | 3/3 vs 0/3 gives p = 0.1. With m = 4, p_adj = 0.4, so `cant_tell`. `p_aa` = 1.0 |
| k needed (§5) | 5 is right: 5/5 vs 0/5 is p = 0.0079, ×4 = 0.032 < 0.05, while K′ = 4 gives 0.114. The "$0.08" matches 15 runs at the observed $0.0051 per run |
| Transcripts (§6) | `double-refund.{A,B}.{1..3}.json` and `double-refund.Aprime.{4..6}.json` |
| Cost vs my ledger | A $0.0083275, B $0.029202, A′ $0.0080875: equal to tokens × list price to the cent |
| Markdown (§6) | Tables, with the same content as the text |
| Interleaving (§2) | Not directly visible, but the cost-cap run below finished exactly A1 and B1, which fits A1, B1, A′1 |

**Two live failure paths, also fine:**

1. **A side that can't run (§2):** `--model gpt-4o --model gpt-6.2-sol --repeat 2`. gpt-6.2-sol returns HTTP 400 on Chat Completions with function tools.
   - Exit 2, with `PARTIAL: runs skipped after 5 of 6 planned runs`.
   - It prints `Side B: no run completed (HTTP 400 … use /v1/responses or set reasoning_effort to 'none'.)`.
   - Outcomes: `0 completed, 1 errored, 1 skipped`, and `"compared": false`.

   This is a useful real-world case for the README: OpenAI's newest sol models can't be compared on Chat Completions at all.
2. **Cost cap (§2):** `--max-cost-usd 0.01`.
   - Exit 2, with `PARTIAL: cost cap reached after 2 of 9 planned runs`.
   - It overshoots by one run, as documented ($0.012).
   - Per-side warnings follow §10.2.

### Deviation: §10.1, the summary count and the "tested" count disagree

From the main run:

```
Summary
  No world difference was likely real. 0 were can't tell.

4 differences were tested across 1 test; "likely real" is corrected within each test, not across tests.
```

The skipped-side run has the same pattern: `0 were can't tell` next to `2 differences were tested`, where the 2 are outcome features labelled `can't tell (too few completed runs)`.

- **SPEC §10.1:** "the summary's `<n> were can't tell` and the report line's `<m> differences were tested` count **the same set of features**, so they can never contradict each other."
- **What's happening:** `n` counts world features only, while `m` also counts call, order and outcome features (the Holm family).
- **Why it matters:** a reader sees "0 can't tell" and then "4 tested", which is exactly the contradiction §10.1 rules out. Either `n` should count the same family, or the line should say "4 differences (0 world) were tested". That's the coordinator's call. Not fixed here.

### Minor notes (not SPEC violations)

1. **The running estimate arrives too late to help at small K.** §2 says to print after 3 completed live runs on **each** live side. A′ counts as a live side, so with K=3 the line appears only after all 9 runs: "$0.05 so far; plan about $0.05". Suggestion: count A and B only, or print after the first full round.
2. **The tokens line appears twice when there's one test:** once at the end of the test block, and again as the §6 item 5 per-side line. §6 item 4 doesn't list a per-test tokens line.
3. **Side names with provider prefixes make every row long** (`anthropic_messages:claude-sonnet-5-5` in every column). That's Product's call.

### Not checked

- `--prompt` compares, `scripted:<dir>`, `--quiet`, and `--no-aa` on live runs.
- 429 and 5xx retries on a real provider.
- K ≥ 10 on live runs.
- A world difference that comes out `likely real` live: both models agreed on the world here.
