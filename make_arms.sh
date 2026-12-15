#!/bin/sh
# Build one folder per arm: a copy of suite/ plus a botcage.yaml naming the model.
# botcage 0.1 has no --model flag (that is v0.2), so each arm is its own folder.
set -e
cd "$(dirname "$0")"
arm() { # name model provider pin pout extra_params
  d=arms/$1; rm -rf "$d"; mkdir -p "$d"; cp suite/* "$d"/
  { echo "model: $2"; [ -n "$3" ] && echo "provider: $3"; [ -n "$6" ] && echo "params: $6"
    echo "pricing:"; echo "  $2: {input_per_mtok: $4, output_per_mtok: $5}"; } > "$d/botcage.yaml"
}
arm gpt-4o-a          gpt-4o            ""                 2.50 10.00 ""
arm gpt-4o-b          gpt-4o            ""                 2.50 10.00 ""
arm gpt-6-luna        gpt-6-luna        ""                 0.10 0.50  "{reasoning_effort: none}"
arm gpt-6-sol         gpt-6-sol         ""                 2.00 10.00 "{reasoning_effort: none}"
arm claude-sonnet-5-5 claude-sonnet-5-5 anthropic_messages 2.00 10.00 ""
arm claude-haiku-5-5  claude-haiku-5-5  anthropic_messages 0.10 0.50  ""
