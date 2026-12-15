#!/bin/sh
# Usage: run_arm.sh <arm> <repeat> <label> <max_cost_usd>
set -e
cd "$(dirname "$0")"; . ./env.sh
mkdir -p results/$3
.venv/bin/botcage check arms/$1 --repeat $2 --max-cost-usd $4 \
  --json results/$3/$1.json --transcripts results/$3/tx-$1 > results/$3/$1.txt 2>&1 || true
.venv/bin/python ledger.py add results/$3/$1.json "$3:$1"
