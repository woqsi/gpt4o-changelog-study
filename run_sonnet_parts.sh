#!/bin/sh
# Sonnet arm, one botcage process per scenario in parallel (Sonnet is the slowest arm).
cd "$(dirname "$0")"; . ./env.sh
mkdir -p results/study/sonnet-parts
for f in arms/claude-sonnet-5-5/s*.botcage.yaml; do
  s=$(basename $f .botcage.yaml)
  ( .venv/bin/botcage check $f --repeat 50 --max-cost-usd 1.40 \
      --json results/study/sonnet-parts/$s.json --transcripts results/study/sonnet-parts/tx-$s \
      > results/study/sonnet-parts/$s.txt 2>&1
    .venv/bin/python ledger.py add results/study/sonnet-parts/$s.json "study:claude-sonnet-5-5:$s" ) &
done
wait
echo done > results/study/sonnet-parts/DONE
