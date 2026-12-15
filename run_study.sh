#!/bin/sh
# Full study: k=50 per scenario per arm, arms in parallel. Each arm has its own cost cap.
cd "$(dirname "$0")"
.venv/bin/python ledger.py check 22 || exit 1
./run_arm.sh gpt-4o-a          50 study 4.00 &
./run_arm.sh gpt-4o-b          50 study 4.00 &
./run_arm.sh gpt-6-luna        50 study 1.00 &
./run_arm.sh gpt-6-sol         50 study 4.00 &
./run_arm.sh claude-sonnet-5-5 50 study 8.00 &
./run_arm.sh claude-haiku-5-5  50 study 1.00 &
wait
.venv/bin/python ledger.py total
