#!/bin/bash
#SBATCH --job-name=fm-slice-c
#SBATCH --partition=vcggpu
#SBATCH --nodelist=nodevcggpu02
#SBATCH --gres=gpu:2
#SBATCH --cpus-per-task=12
#SBATCH --mem=64G
#SBATCH --time=1-12:00:00
#SBATCH --output=/home/csgrad/vbork001/fm-extract-20261116/learnplus/slice/slice-c-%j.log
REPO=/home/csgrad/vbork001/frontiermemory-experiment-20261024
cd "$REPO" || exit 1
source official/vm/lib.sh
L=/home/csgrad/vbork001/fm-extract-20261116/learnplus
E=/home/csgrad/vbork001/fm-learnplus-env
MODEL=qwen3.8:27b-mtp-q4_K_M
CODE=$E/code-e7ff3ef
HERMES=/home/csgrad/vbork001/.cache/fm-hermes-pin/source
HERMES_PR=$E/hermes-pin-pr
CIDS=${CIDS:-"C-1 C-2 C-3"}
CORPUS=$REPO/data/corpus/v1.1/inputs
UVPY=/home/csgrad/vbork001/.local/share/uv/python/cpython-3.14.10-linux-x86_64-gnu
UVPY_LINK=/home/csgrad/vbork001/.local/share/uv/python/cpython-3.14-linux-x86_64-gnu

model_up "$REPO" || exit 1
step "model up on port $PORT"
for ID in $CIDS; do
  W=$L/sessions/$ID
  if [ -e "$W" ]; then step "$ID exists, skipping"; continue; fi
  mkdir -p "$W"/{workspace,logs,memory,home}
  { echo "cond=C id=$ID hermes=$(git -C "$HERMES_PR" rev-parse HEAD) code=$CODE"; sha256sum "$CODE"/*.py; } > "$W/run-info.txt"
  step "$ID: stock writer on Hermes with the PR fixes"
  date -u +%FT%TZ > "$W/started"
  timeout --signal=TERM --kill-after=60 21600 apptainer exec --contain --cleanenv --home "$W/home:/home/writer" --pwd /workspace \
    --bind "$CORPUS:/evidence/inputs:ro" --bind "$E/venv:$E/venv:ro" --bind "$UVPY:$UVPY:ro" --bind "$UVPY:$UVPY_LINK:ro" \
    --bind "$HERMES_PR:$HERMES:ro" --bind "$CODE:/code:ro" --bind "$W/workspace:/workspace" --bind "$W/logs:/logs" --bind "$W/memory:/memory" \
    --env OPENAI_API_KEY=local-placeholder --env FM_LOCAL_BASE_URL=http://127.0.0.1:$PORT/v1 \
    --env HERMES_CODEX_TTFB_TIMEOUT_SECONDS=900 --env HERMES_CODEX_EVENT_STALE_TIMEOUT_SECONDS=900 --env HERMES_API_CALL_STALE_TIMEOUT=1800 \
    "$E/writer.sif" "$E/venv/bin/python" /code/run_original.py --model "openai/$MODEL" --reasoning-effort max --logs /logs --output /memory \
    > "$W/writer.out" 2> "$W/writer.err"
  echo $? > "$W/exit_code"; date -u +%FT%TZ > "$W/finished"
  step "$ID: exit $(cat "$W/exit_code"); $(python3 -c "import json;d=json.load(open('$W/logs/hermes-result.json'));print({k:d.get(k) for k in ('ok','error','tool_call_counts')})" 2>&1 | cut -c1-300)"
done
kill $RELAY_PID $OLLAMA_PID 2>/dev/null; pkill -u "$USER" -x ollama; sleep 10
ORDER=""
for ID in $CIDS; do [ -f "$L/sessions/$ID/memory/MEMORY.md" ] && ORDER="$ORDER $ID"; done
step "trials for:$ORDER"
[ -n "$ORDER" ] && ORDER="$ORDER" SKIP_E2E=1 SLURM_JOB_ID=$SLURM_JOB_ID bash official/vm/run-slice.sbatch
step "SLICE_C_DONE"
