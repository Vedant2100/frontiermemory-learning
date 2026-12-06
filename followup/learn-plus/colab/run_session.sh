#!/usr/bin/env bash
set -uo pipefail

COND=$1
ID=$2
DEADLINE=${3:-21000}
LIMIT=${4:-21600}
ROOT=/opt/fmw
CODE=/opt/fmw/learn-plus
RUN=/runs/$ID
SESS=/sess/$ID
if [ -e "$RUN" ] || [ -e "$SESS" ]; then echo "run dir for $ID exists"; exit 2; fi
if [ -e /workspace ]; then mv /workspace "/runs/workspace-before-$ID"; fi
mkdir -p "$RUN" "$SESS" /workspace
chown fmw:fmw "$SESS" /workspace
chmod 755 /sess

export OPENAI_API_KEY=local
export FM_LOCAL_BASE_URL=http://127.0.0.1:11434/v1
export HERMES_CODEX_TTFB_TIMEOUT_SECONDS=900 HERMES_CODEX_EVENT_STALE_TIMEOUT_SECONDS=900 HERMES_API_CALL_STALE_TIMEOUT=1800
export PYTHONPATH="$ROOT/source"
MODEL=openai/qwen3.8:27b-mtp-q4_K_M

date -u +%FT%TZ > "$RUN/started"
AS="runuser -u fmw -- env OPENAI_API_KEY=$OPENAI_API_KEY FM_LOCAL_BASE_URL=$FM_LOCAL_BASE_URL HERMES_CODEX_TTFB_TIMEOUT_SECONDS=900 HERMES_CODEX_EVENT_STALE_TIMEOUT_SECONDS=900 HERMES_API_CALL_STALE_TIMEOUT=1800 PYTHONPATH=$PYTHONPATH HOME=/home/fmw"
case "$COND" in
  A) timeout --signal=KILL "$LIMIT" $AS "$ROOT/venv/bin/python" "$CODE/run_original.py" \
       --model "$MODEL" --reasoning-effort max --logs "$SESS/logs" --output "$SESS/memory" ;;
  B) timeout --signal=KILL "$LIMIT" $AS "$ROOT/venv/bin/python" "$CODE/hermes_learn_plus.py" \
       --model "$MODEL" --reasoning-effort max --logs "$SESS/logs" --output "$SESS/memory" \
       --inputs /evidence/inputs --workspace /workspace --deadline-sec "$DEADLINE" ;;
  *) echo "unknown condition $COND"; exit 2 ;;
esac
echo $? > "$RUN/exit_code"
pkill -u fmw 2>/dev/null
mv "$SESS/logs" "$RUN/logs" 2>/dev/null
mv "$SESS/memory" "$RUN/memory" 2>/dev/null
date -u +%FT%TZ > "$RUN/finished"
mv /workspace "$RUN/workspace"
cp /runs/ollama-server.log "$RUN/ollama-server.log" 2>/dev/null
tar -czf "/runs/$ID.tgz" -C /runs "$ID"
echo "SESSION_DONE $ID exit=$(cat "$RUN/exit_code")"
