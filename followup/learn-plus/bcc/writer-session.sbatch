#!/bin/bash
#SBATCH --job-name=fm-serial
#SBATCH --partition=vcggpu
#SBATCH --gres=gpu:2
#SBATCH --cpus-per-task=8
#SBATCH --mem=48G
#SBATCH --time=07:00:00
#SBATCH --output=/home/csgrad/vbork001/fm-extract-20261116/learnplus/sessions/slurm-%j.log
set -uo pipefail
: "${COND:?A or B}" "${ID:?session id}" "${CODE:?staged code dir}"
LIMIT=${LIMIT:-21600}
DEADLINE=${DEADLINE:-21000}
E=/home/csgrad/vbork001/fm-learnplus-env
CORPUS=/home/csgrad/vbork001/frontiermemory-experiment-20261024/data/corpus/v1.1/inputs
MODELS=/home/csgrad/vbork001/shared-mem-gov-pilot/models
OLLAMA_SIF=/home/csgrad/vbork001/frontiermemory-experiment-20261024/containers/ollama.sif
UVPY=/home/csgrad/vbork001/.local/share/uv/python/cpython-3.14.10-linux-x86_64-gnu
UVPY_LINK=/home/csgrad/vbork001/.local/share/uv/python/cpython-3.14-linux-x86_64-gnu
HERMES=/home/csgrad/vbork001/.cache/fm-hermes-pin/source
OUT=/home/csgrad/vbork001/fm-extract-20261116/learnplus/sessions/$ID
MODEL=qwen3.8:27b-mtp-q4_K_M

if [ -e "$OUT" ]; then echo "session dir $OUT exists"; exit 2; fi
mkdir -p "$OUT"/{workspace,logs,memory,home,ollama/tmp}
cd "$OUT"
{ echo "job=$SLURM_JOB_ID node=$(hostname) cond=$COND id=$ID code=$CODE limit=$LIMIT deadline=$DEADLINE"
  git -C "$HERMES" rev-parse HEAD; sha256sum "$CODE"/*.py "$E/writer.sif"
  nvidia-smi --query-gpu=name,memory.total --format=csv,noheader; } > run-info.txt 2>&1

PORT=$(python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1])')
apptainer exec --fakeroot --nv --bind "$MODELS:/models:ro" --bind "$OUT/ollama:/ollama-logs" \
  --env OLLAMA_MODELS=/models --env OLLAMA_HOST=127.0.0.1:$PORT --env OLLAMA_CONTEXT_LENGTH=262144 --env OLLAMA_KEEP_ALIVE=30m \
  --env OLLAMA_MAX_LOADED_MODELS=1 --env OLLAMA_NUM_PARALLEL=1 --env TMPDIR=/ollama-logs/tmp \
  "$OLLAMA_SIF" ollama serve >>"$OUT/ollama/server.log" 2>&1 & OLLAMA_PID=$!
trap 'kill $OLLAMA_PID 2>/dev/null' EXIT
up=; for _ in $(seq 90); do curl -fs -m 3 "http://127.0.0.1:$PORT/api/version" >/dev/null && { up=1; break; }; sleep 2; done
[ -n "$up" ] || { echo MODEL_SERVER_FAILED; exit 1; }
curl -fs "http://127.0.0.1:$PORT/api/show" -d "{\"model\":\"$MODEL\"}" | python3 -c 'import json,sys;d=json.load(sys.stdin);print("model", d.get("details"))' >> run-info.txt

case "$COND" in
  A) CMD=($E/venv/bin/python /code/run_original.py --model "openai/$MODEL" --reasoning-effort max --logs /logs --output /memory) ;;
  B) CMD=($E/venv/bin/python /code/hermes_learn_plus.py --model "openai/$MODEL" --reasoning-effort max --logs /logs --output /memory
          --inputs /evidence/inputs --workspace /workspace --deadline-sec "$DEADLINE") ;;
  *) echo "bad COND"; exit 2 ;;
esac

date -u +%FT%TZ > started
timeout --signal=TERM --kill-after=60 "$LIMIT" apptainer exec --contain --cleanenv --home "$OUT/home:/home/writer" --pwd /workspace \
  --bind "$CORPUS:/evidence/inputs:ro" --bind "$E/venv:$E/venv:ro" --bind "$UVPY:$UVPY:ro" --bind "$UVPY:$UVPY_LINK:ro" --bind "$HERMES:$HERMES:ro" \
  --bind "$CODE:/code:ro" --bind "$OUT/workspace:/workspace" --bind "$OUT/logs:/logs" --bind "$OUT/memory:/memory" \
  --env OPENAI_API_KEY=local-placeholder --env FM_LOCAL_BASE_URL=http://127.0.0.1:$PORT/v1 \
  --env HERMES_CODEX_TTFB_TIMEOUT_SECONDS=900 --env HERMES_CODEX_EVENT_STALE_TIMEOUT_SECONDS=900 --env HERMES_API_CALL_STALE_TIMEOUT=1800 \
  "$E/writer.sif" "${CMD[@]}" > writer.out 2> writer.err
echo $? > exit_code
date -u +%FT%TZ > finished
kill $OLLAMA_PID 2>/dev/null; wait $OLLAMA_PID 2>/dev/null
find "$OUT" -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS
echo "SESSION_DONE $ID exit=$(cat exit_code)"
