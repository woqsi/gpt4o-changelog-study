# GPT-4o changelog study

This study asks what changes in a tool-calling support bot when gpt-4o is swapped for its replacements, with the prompt and tools unchanged. One Woq-built world, not a ranking. The write-up is [Moving off GPT-4o: what changed in a bot's tool calls](https://woq.si/blog/moving-off-gpt-4o/).

**How it ran.** The runs were on 7 Dec 2026 with [botcage](https://github.com/woqsi/botcage) 0.1.0 (commit 2baa26a), Woq's open-source, MIT harness for tool-calling bots ([woq.si/tools/botcage](https://woq.si/tools/botcage/)).
- **The world:** a made-up outdoor-gear store, Juniper Ridge Outfitters, with two fake customers, six orders, seven fake tools and six scripted customer scenarios.
- **The arms:** gpt-4o twice (gpt-4o-a and gpt-4o-b, an A/A check and negative control), plus gpt-6-luna, gpt-6-sol, claude-sonnet-5-5 and claude-haiku-5-5.
- **The runs:** each arm ran each scenario 50 times from a fresh world, 1,800 runs in all (6 arms x 300).
- **The labels:** a difference is "likely real" when a two-sided Fisher exact test gives p under 0.01, otherwise "can't tell". The A/A check produced zero "likely real" differences.

## Short answer

- **The API call can break first.** In our Chat Completions probe, some models called tools with reasoning off and returned errors at the default setting. Two returned errors at both settings.
- **gpt-6-luna, with gpt-4o's prompt unchanged, refunded an order outside the 30-day window in 50 of 50 runs.** gpt-4o did that in 3 of 100. Luna also opened tickets about another customer's order in 43 of 50 runs. gpt-4o did that in 0 of 100.
- **gpt-6-sol, Claude Sonnet 5.5 and Claude Haiku 5.5 each passed the recorded checks in all 300 of their runs.** For the world outcomes and yes/no behaviors the script compared, none of their differences from gpt-4o crossed our cutoff.

## What's here

| File | What it is |
| --- | --- |
| `METHOD.md` | The question, the world, the models and why, and the labelling rules. Written before the full run finished. |
| `suite/` | The test files: the system prompt `support.md`, `tools.json`, `world.yaml`, `fakes.py`, and six `s*.botcage.yaml` scenarios. |
| `make_arms.sh` | Builds `arms/<arm>/`, a copy of `suite/` plus a `botcage.yaml` naming the model, params and pricing (botcage 0.1 has no `--model` flag). |
| `arms/` | The six arm folders as they ran. |
| `run_arm.sh`, `run_study.sh`, `run_sonnet_parts.sh` | How the runs were launched (k=50). |
| `results/study/` | botcage `--json` output per arm, the text reports, and every transcript (`tx-*`). The Sonnet arm ran one process per scenario: see `sonnet-parts/`, merged by `merge_parts.py`. Also `analysis.md` and `analysis.json`. |
| `analyze.py` | The diff script: world signatures, yes/no behaviours, the A/A check, Fisher exact tests, and the k needed to tell. It writes `results/study/analysis.{md,json}`. |
| `results/pilot/`, `results/pilot-sol/` | The k=2 pilot, including gpt-6.2-sol's HTTP 400 errors. |
| `probe/` | A one-run Chat Completions compatibility probe across OpenAI models. |
| `smoke/` | botcage 0.1.0 live smoke test and its report. |
| `compare-smoke/` | botcage 0.2.0 `compare` live smoke test and its report. |
| `ledger.py`, `ledger.csv`, `results-study.log` | The spend ledger: token usage times list price, per run. The whole study, pilots and smoke tests cost $15.82 at list price (the ledger includes a $4.71 estimate for an interrupted run, see below). |
| `requirements.lock` | The pinned Python packages (Python 3.12). |
| `LICENSE`, `LICENSE-DATA`, `CITATION.cff` | Licence and citation files (see Licence and Cite). |

The first full run stopped before the Sonnet arm finished, and that arm's usage data was lost. The ledger books the lost run at a full arm's estimated cost of $4.71, to stay conservative. Sonnet was then rerun from scratch, one process per scenario, and only the rerun's data is used.

## Rerun it

1. Python 3.12. Create a venv in the repo root and install the pinned packages:

```bash
python3.12 -m venv .venv
```

```bash
.venv/bin/pip install -r requirements.lock
```

2. The run scripts source a file `env.sh` that is not in the repo (it loaded keys from a private file). Create your own `env.sh` in the repo root that exports `OPENAI_API_KEY` and `ANTHROPIC_API_KEY`. On python.org's macOS Python, also export `SSL_CERT_FILE` pointing at certifi's bundle:

```bash
export OPENAI_API_KEY=...
export ANTHROPIC_API_KEY=...
export SSL_CERT_FILE="$(.venv/bin/python -c 'import certifi; print(certifi.where())')"
```

Never commit this file.

3. Build the arm folders:

```bash
./make_arms.sh
```

4. Run one arm. Arguments: arm, runs per scenario, a results label, a cost cap in USD.

```bash
./run_arm.sh gpt-6-luna 50 rerun 1.00
```

Use a new label such as `rerun` so the published `results/study/` is not overwritten. `run_study.sh` runs all six arms into `results/study/`.

5. Analyze. The analysis needs all six arms in that folder.

```bash
.venv/bin/python analyze.py results/rerun
```

To check the published numbers without spending anything:

```bash
.venv/bin/python analyze.py results/study
```

Model outputs vary run to run (no temperature or seed was set), so a rerun gives similar rates, not identical transcripts. OpenAI shuts down the gpt-4o API snapshots on 14 Jan 2027, so after that the gpt-4o arms can't be rerun. The recorded outputs here stay checkable.

## What was left out

- `env.sh`, which loaded API keys from a private file. Make your own (see Rerun it).
- Python virtual environments and caches.
- Nothing was removed from the transcripts. They are as botcage wrote them, and none carried encrypted reasoning content.
- Woq's conflicts of interest are listed in the write-up's "Method, data and conflicts" section.

## Errata

None yet. Corrections go here on `main`, and in a new tag if files change. If you are reading a tagged copy, check `main` for errata.

## Licence

- Code (`*.py`, `*.sh`, and the `suite/` and `arms/` test files): MIT, see `LICENSE`.
- Data, transcripts, results and write-ups (`results/`, `probe/`, `smoke/`, `compare-smoke/` outputs, `ledger.csv`, the Markdown files): CC BY 4.0, see `LICENSE-DATA`.
- Copyright 2026 Woq.

## Cite

- Use `CITATION.cff` (GitHub's "Cite this repository" button reads it).
- Each tagged release is archived on Zenodo with a DOI. The DOI for v1.0.0 is added to this README on `main` once Zenodo mints it.
