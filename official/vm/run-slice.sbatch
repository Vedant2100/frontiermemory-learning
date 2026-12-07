#!/bin/bash
#SBATCH --job-name=fm-slice
#SBATCH --partition=vcggpu
#SBATCH --nodelist=nodevcggpu02
#SBATCH --gres=gpu:2
#SBATCH --cpus-per-task=12
#SBATCH --mem=64G
#SBATCH --time=1-08:00:00
#SBATCH --output=/home/csgrad/vbork001/fm-extract-20261116/learnplus/slice/slice-%j.log
REPO=/home/csgrad/vbork001/frontiermemory-experiment-20261024
cd "$REPO" || exit 1
source official/vm/lib.sh
L=/home/csgrad/vbork001/fm-extract-20261116/learnplus
E=/home/csgrad/vbork001/fm-learnplus-env
OUTS=$L/slice
MODEL=qwen3.8:27b-mtp-q4_K_M; JUDGE=anthropic/claude-opus-5-5
ORDER=${ORDER:-"A-1 B-1 A-2 B-2 A-3 B-3"}
HARNESS=${HARNESS:-"fm_local.hermes_local:LocalHermes"}
PREFIX=${PREFIX:-fm-slice}
PR_CODE=$E/code-pr-fc37f6b
CORPUS=$REPO/data/corpus/v1.1/inputs
UVPY=/home/csgrad/vbork001/.local/share/uv/python/cpython-3.14.10-linux-x86_64-gnu
UVPY_LINK=/home/csgrad/vbork001/.local/share/uv/python/cpython-3.14-linux-x86_64-gnu
HERMES=/home/csgrad/vbork001/.cache/fm-hermes-pin/source

model_up "$REPO" || exit 1
step "model up on port $PORT, relay $RELAY_PORT; harness $HARNESS; prefix $PREFIX; order $ORDER"

if [ "${SKIP_E2E:-0}" != 1 ]; then
  W=$L/sessions/PR-e2e-1
  if [ -e "$W" ]; then
    step "e2e: $W exists, skipping"
  else
    mkdir -p "$W"/{workspace,logs,memory,home}
    sha256sum "$PR_CODE"/*.py > "$W/code.sha256"
    step "e2e: PR coverage-mode writer session"
    date -u +%FT%TZ > "$W/started"
    timeout --signal=TERM --kill-after=60 21600 apptainer exec --contain --cleanenv --home "$W/home:/home/writer" --pwd /workspace \
      --bind "$CORPUS:/evidence/inputs:ro" --bind "$E/venv:$E/venv:ro" --bind "$UVPY:$UVPY:ro" --bind "$UVPY:$UVPY_LINK:ro" \
      --bind "$HERMES:$HERMES:ro" --bind "$PR_CODE:/code:ro" --bind "$W/workspace:/workspace" --bind "$W/logs:/logs" --bind "$W/memory:/memory" \
      --env OPENAI_API_KEY=local-placeholder --env FM_HERMES_BASE_URL=http://127.0.0.1:$PORT/v1 \
      --env HERMES_CODEX_TTFB_TIMEOUT_SECONDS=900 --env HERMES_CODEX_EVENT_STALE_TIMEOUT_SECONDS=900 --env HERMES_API_CALL_STALE_TIMEOUT=1800 \
      "$E/writer.sif" "$E/venv/bin/python" /code/hermes_dream.py --model "openai/$MODEL" --reasoning-effort max --logs /logs --output /memory \
      --coverage --inputs /evidence/inputs --workspace /workspace --deadline-sec 21000 > "$W/writer.out" 2> "$W/writer.err"
    echo $? > "$W/exit_code"; date -u +%FT%TZ > "$W/finished"
    step "e2e: exit $(cat "$W/exit_code"); $(python3 -c "import json;d=json.load(open('$W/logs/hermes-result.json'));print({k:d.get(k) for k in ('ok','partial','error','coverage_missing','backend')})")"
  fi
fi

vm_boot 8 40G || exit 1
G 'grep -q "\"enabled\":false" /etc/docker/daemon.json' || { echo "BUILD_CACHE_GC_NOT_OFF"; exit 1; }
G 'sudo docker ps -aq | xargs -r sudo docker rm -f >/dev/null 2>&1; sudo docker network prune -f >/dev/null 2>&1; for i in 1 2 3 4 5 6; do sudo docker pull -q '"$PROBE_IMAGE"' >/dev/null && break; sleep 20; done; sudo docker image inspect '"$PROBE_IMAGE"' >/dev/null' || { echo "PROBE_IMAGE_MISSING"; exit 1; }
G 'umask 077; cat > ~/.judge-key' < "$HOME/.config/frontiermemory/anthropic-api-key"
"${SCP[@]}" "$REPO/official/fm_local" fm@127.0.0.1:official/
G "mkdir -p ~/official/frontiermemory/mem-learnplus"
for S in $ORDER; do G "[ -d ~/official/frontiermemory/mem-learnplus/$S ]" || "${SCP[@]}" "$L/sessions/$S/memory" "fm@127.0.0.1:official/frontiermemory/mem-learnplus/$S"; done
ENV="cd ~/official/frontiermemory; export PATH=\$PWD/.venv/bin:\$PATH PYTHONPATH=\$HOME/official FM_LOCAL_BASE_URL=http://10.0.2.2:$RELAY_PORT/v1 OPENAI_API_KEY=local-placeholder; unset OPENAI_BASE_URL ANTHROPIC_API_KEY"
H="sudo env PATH=\$PATH PYTHONPATH=\$PYTHONPATH FM_LOCAL_BASE_URL=\$FM_LOCAL_BASE_URL OPENAI_API_KEY=\$OPENAI_API_KEY bash \$HOME/official/fm_local/with_judge_key.sh"
COMMON="-m openai/$MODEL -e docker --allow-host 10.0.2.2"
FILTER="-i 'awilix-release-tier-*' -i 'build-word2vec*' -i 'cookie-store*' -i 'customer-delivery*' -i 'dapt-*'"
HARBOR_EXTRA="-n 1 $FILTER --ve GRADING_MODEL=$JUDGE --ve 'ANTHROPIC_API_KEY=\${JUDGE_ANTHROPIC_KEY}'"

run_tasks() {
  local job=$1 mem=$2
  if G "[ -f ~/official/frontiermemory/jobs/$job/config.json ]"; then
    step "$job: resuming"
    G "$ENV; $H harbor jobs resume -p jobs/$job 2>&1 | tail -1 | cut -c1-140"
  else
    step "$job: starting with $mem"
    G "$ENV; $H frontier-memory run-tasks --harness $HARNESS $COMMON --tasks data/tasks-fm -k 1 --effort max --memory $mem --job-name $job --jobs-dir jobs -- $HARBOR_EXTRA 2>&1 | tail -1 | cut -c1-140"
  fi
  G "sudo chown -R fm:fm ~/official/frontiermemory/jobs/$job"
}

for S in $ORDER; do
  JOB=$PREFIX-$S
  run_tasks "$JOB" "mem-learnplus/$S"
  for round in 1 2 3; do
    n=$(G "$ENV; python3 ~/official/fm_local/set_tools.py set-aside jobs/$JOB")
    step "$JOB: round $round: $n trial(s) with no reward set aside"
    [ "$n" = 0 ] && break
    run_tasks "$JOB" "mem-learnplus/$S"
  done
  G "$ENV; frontier-memory score jobs/$JOB 2>&1 | tail -12 | cut -c1-110; python3 ~/official/fm_local/set_tools.py summary jobs/$JOB > ~/summary-$JOB.jsonl"
  "${SCP[@]}" "fm@127.0.0.1:summary-$JOB.jsonl" "$OUTS/"
  step "$JOB: SLICE_RUN_DONE $(wc -l < "$OUTS/summary-$JOB.jsonl") trials"
done

vm_stop; trap - EXIT; kill $OLLAMA_PID 2>/dev/null; pkill -u "$USER" -x ollama
step "SLICE_DONE"
