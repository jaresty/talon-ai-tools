#!/usr/bin/env bash
# craft-pack-eval run-agent.sh — invoke haiku agent for a scenario
# Usage: bash run-agent.sh <scenario-letter>
set -euo pipefail

SCENARIO="${1:-}"
BAR_BIN="${2:-}"
if [[ -z "$SCENARIO" ]]; then
  echo "Usage: run-agent.sh <A|B|C|D|E|F|G|H|I|J|K|L|M|N> <path-to-bar-binary>" >&2
  exit 1
fi
if [[ -z "$BAR_BIN" ]]; then
  echo "Error: bar binary path is required as second argument — use /tmp/bar-new for dev build or \$(which bar) for installed." >&2
  exit 1
fi

SKILL_DIR="$(cd "$(dirname "$0")" && pwd)"
META="$SKILL_DIR/scenarios/$SCENARIO/meta.json"
DIR="/tmp/haiku-test-${SCENARIO}${RUN_ID:+-$RUN_ID}"  # RUN_ID lets runs of one scenario go in parallel
TRANSCRIPT="$DIR/transcript.jsonl"
TOOL_RESULT_MARKER='"type":"tool_result"'

if [[ ! -f "$META" ]]; then
  echo "Error: scenarios/$SCENARIO/meta.json not found." >&2
  exit 1
fi

if [[ ! -d "$DIR" ]]; then
  echo "Error: $DIR does not exist. Run setup.sh $SCENARIO first." >&2
  exit 1
fi

# Load task prompt and flags from SSOT: scenarios/<X>/meta.json
TASK_PROMPT=$(jq -r '.task_prompt' "$META")
NO_CODE=$(jq -r '.no_code // false' "$META")

# Build the craft-pack system prompt using the required bar binary
BAR_CMD="$BAR_BIN"
# Prepend bar binary's directory to PATH so agent `bar` calls use the same binary
BAR_DEV_DIR="$(dirname "$BAR_CMD")"
BAR_DEV_NAME="$(basename "$BAR_CMD")"
if [[ "$BAR_DEV_NAME" != "bar" ]]; then
  # binary isn't named 'bar' — create a temp wrapper dir
  BAR_DEV_DIR="/tmp/bar-dev-bin"
  mkdir -p "$BAR_DEV_DIR"
  cp "$BAR_CMD" "$BAR_DEV_DIR/bar"
fi
export PATH="$BAR_DEV_DIR:$PATH"
if [[ -n "${SYSTEM_PROMPT_FILE:-}" ]]; then
  # Replay a saved (possibly edited) system prompt instead of building one.
  SYSTEM_PROMPT="$(cat "$SYSTEM_PROMPT_FILE")"
else
  SYSTEM_PROMPT="$("$BAR_CMD" build ${TOKENS:-make witness ground gate falsify atomic} --embed --subject "$TASK_PROMPT" < /dev/null)"
fi
printf '%s\n' "$SYSTEM_PROMPT" > "$DIR.system-prompt.txt"
if [[ -z "$SYSTEM_PROMPT" ]]; then
  echo "Error: $BAR_CMD build make witness ground gate falsify atomic produced no output." >&2
  exit 1
fi

FULL_PROMPT="Working directory: $DIR

Carry out the request in your system prompt."

echo "=== Running haiku agent for scenario $SCENARIO ==="
echo "Model: ${MODEL:-claude-haiku-4-5}"
echo "Bar binary: $BAR_CMD"
echo "Working directory: $DIR"
echo "Task: $TASK_PROMPT"
echo ""

cd "$DIR"
claude -p "$FULL_PROMPT" \
  --system-prompt "$SYSTEM_PROMPT" \
  --model "${MODEL:-claude-haiku-4-5}" \
  --allowedTools "Bash,Read,Edit,Write" \
  --permission-mode bypassPermissions \
  --setting-sources project \
  --output-format stream-json \
  --verbose \
  > "$TRANSCRIPT" 2>&1

echo ""
echo "=== Gate check: expecting tool_result in transcript ==="
if [[ "$NO_CODE" == "true" ]]; then
  echo "PASS: no-code scenario — tool_result gate skipped (prose-only output expected)"
elif grep -q "$TOOL_RESULT_MARKER" "$TRANSCRIPT"; then
  TOOL_RESULT_COUNT=$(grep -c "$TOOL_RESULT_MARKER" "$TRANSCRIPT" || true)
  echo "PASS: transcript contains $TOOL_RESULT_COUNT tool_result block(s)"
else
  echo "FAIL: transcript contains no tool_result blocks — agent made no tool calls" >&2
  echo "Transcript saved to: $TRANSCRIPT" >&2
  exit 1
fi

echo ""
echo "Transcript saved to: $TRANSCRIPT"
echo ""
echo "=== Final agent output ==="
cat "$TRANSCRIPT" \
  | python3 -c "
import sys, json
for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    try:
        obj = json.loads(line)
        if obj.get('type') == 'result':
            print(obj.get('result', ''))
    except json.JSONDecodeError:
        pass
"
