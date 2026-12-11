#!/bin/bash
# Arms amendment B8: recover the search arm from the Dec 8-9 Ollama stall, then continue the B7 arms. A copy of
# next-recover-d122.sh with the B8 window, job and logs; run by run-recover-b8.sbatch after job 335495 ends. Original notes:
# D123, arms amendment B3: recover the placebo arm from the documented D122 Ollama hang, then continue the study.
# Queued in official/vm/NEXT before the placebo set ends; the hold runs it when the placebo set stops on its serving check,
# as it must (its check doesn't know the incident). Any other stop: it does nothing and the job holds, as before.
# 1. the placebo set's serving check again, with only the D122 window left out (official/vm/serving-incidents.json);
# 2. every placebo trial whose agent ran during the window is set aside (kept in fm-tasks-arm-placebo.incident-d122/),
#    whatever its result, and rerun by resuming the set (the same path as the official no-reward rerun);
# 3. the rerun's own serving, arm and trial checks, with no incident excused;
# 4. then the study continues: next-study-2.sh (read-first, run 4, all-shown, then the arms). Always exits 0.
REPO=/home/csgrad/vbork001/frontiermemory-experiment-20261024; cd "$REPO" || exit 0
OLD=/scratch/$USER/fm-vm/ollama-335495; OLOG=/scratch/$USER/fm-vm/ollama-$SLURM_JOB_ID; LOGF=$REPO/official/logs/study-arms-$SLURM_JOB_ID.log; RES=$REPO/results/official
INC=$REPO/official/vm/serving-incidents-b8.json; JOB=fm-tasks-arm-search
S0=1380; R0=32
step() { echo; echo "=== $(date +%m-%d\ %H:%M:%S) $*"; }
gpus_free() { for _ in $(seq 1 12); do u=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | sort -n | tail -1); [ "$u" -lt 1000 ] && return 0; pkill -u "$USER" -x ollama; sleep 5; done; return 1; }
hold() { step "B8 recovery: HOLD: $*"; echo "$(date) B8 recovery: $*" > official/vm/STUDY_STOPPED; exit 0; }

grep -qs "arm-search: serving check failed\|arm-search: trial check failed\|B8 recovery: search serving faults outside the B8 window\|B8 recovery: the APEX regrade (regrade-b8.sbatch, addendum 2) has not passed\|B8 recovery: grader key check returned\|B8 recovery: rerun serving check failed" official/vm/STUDY_STOPPED || {  # the last: its own Dec 9 hold, cleared by addendum 2
  step "B8 recovery: not the expected stop ($(cat official/vm/STUDY_STOPPED 2>/dev/null)); nothing done"; exit 0; }
LIST=$(python3 - "$RES/summary-$JOB.jsonl" "$INC" <<'PY'
import datetime as dt, json, sys
w = [(dt.datetime.fromisoformat(x["start"]).timestamp(), dt.datetime.fromisoformat(x["end"]).timestamp()) for x in json.load(open(sys.argv[2]))]
ts = lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp() if s else None
for r in map(json.loads, open(sys.argv[1])):
    a, b = ts(r.get("agent_started")), ts(r.get("agent_finished"))
    if a is not None and any(a <= hi and (b is None or b >= lo) for lo, hi in w): print(r["trial"])
PY
) || hold "could not read the search summary"
LIST=$(echo $LIST); N=$(echo $LIST | wc -w)  # LIST, not T: lib.sh sets T (337676 set nothing aside and its rerun ran no trial)
step "B8 recovery: trials whose agent ran during the window: $N ($LIST)"
# Round 1: the 11 trials of the Dec 8-9 windows (337676 held before moving any, so its hold re-enters here with all 11).
# Round 2 (addendum 3): after 337945 reran them, only the trial of the Dec 11 cold-start window, alone. Anything else holds.
AWAY=$JOB.incident-b8; ROUND=1
if grep -qs "B8 recovery: rerun serving check failed" official/vm/STUDY_STOPPED && [ "$N" != 11 ]; then
  [ "$N" = 1 ] && [ "$LIST" = apex-brightpath-market-share__m3gDVdQ ] || hold "rerun serving check failed (window trials now: $N)"
  AWAY=$JOB.incident-b8-cold; ROUND=2
fi
if [ "$ROUND" = 1 ]; then
  step "B8 recovery: the search set stopped as expected; re-checking it with only the B8 window left out"
  python3 official/vm/check-serving.py "$OLD" "$S0" "$R0" --incidents "$INC" | tee -a "$LOGF"
  [ "${PIPESTATUS[0]}" = 0 ] || hold "search serving faults outside the B8 window"
else  # its D99 excuses read agent ends of trials now set aside; it passed in 337676 and 337945 (official/logs/set-*.log)
  step "B8 recovery: round 2 (addendum 3); the Dec 8-9 serving check passed in 337676 and 337945 and is not repeated"
fi
[ -f official/vm/REGRADE_B8_OK ] || hold "the APEX regrade (regrade-b8.sbatch, addendum 2) has not passed"
code=$(curl -s -o /dev/null -w '%{http_code}' -m 60 https://api.anthropic.com/v1/messages -H "x-api-key: $(cat "$HOME/.config/frontiermemory/anthropic-api-key")" \
  -H 'anthropic-version: 2023-06-01' -H 'content-type: application/json' -d '{"model":"claude-opus-5-5","max_tokens":1,"messages":[{"role":"user","content":"ok"}]}')
[ "$code" = 200 ] || hold "grader key check returned HTTP $code"
step "B8 recovery: APEX regrade passed and the grader key answers 200"

if [ -n "$LIST" ]; then
  ( source official/vm/lib.sh; vm_boot 4 8G || exit 1
    G "cd ~/official/frontiermemory/jobs && sudo mkdir -p $AWAY && for t in $LIST; do sudo mv $JOB/\$t $AWAY/ || exit 1; done; n=\$(ls $AWAY | wc -l); echo \$n; [ \$n = $N ]"
    rc=$?; vm_stop; exit $rc ) || hold "could not set the incident trials aside"
  gpus_free || hold "GPUs not free for the rerun"
  s0=$(cat "$OLOG/server.log" 2>/dev/null | wc -l); r0=$(cat "$OLOG/relay.log" 2>/dev/null | wc -l)  # the set starts its own Ollama here; no log yet = 0
  step "B8 recovery: rerunning the set-aside trial(s) by resuming the search set"
  bash official/vm/run-arm.sh search 2>&1 | tee -a "$LOGF"
  tail -80 "$LOGF" | grep -q "ARM_CHECK_FAILED\|INDEX_SHA_MISMATCH\|INDEX_COPY_FAILED\|run-set-v1.sbatch changed" && hold "search arm check failed on the rerun"
  python3 official/vm/check-serving.py "$OLOG" "$s0" "$r0" | tee -a "$LOGF"; [ "${PIPESTATUS[0]}" = 0 ] || hold "rerun serving check failed"
fi
python3 - "$RES/summary-$JOB.jsonl" <<'PY' | tee -a "$LOGF"; [ "${PIPESTATUS[0]}" = 0 ] || hold "search trial check failed after the rerun"
import json, sys
rows = [json.loads(l) for l in open(sys.argv[1])]
bad = [f"{len(rows)} trials"] * (len(rows) != 45) + [f"{sum(not r.get(k) for r in rows)} not {k}" for k in ("valid", "finished") if any(not r.get(k) for r in rows)]
bad += [f"{sum(bool(r.get('model_unavailable')) for r in rows)} model_unavailable"] * any(r.get("model_unavailable") for r in rows)
bad += [f"{sum(r.get('judge_status') not in (None, 'completed') for r in rows)} judge not completed"] * any(r.get("judge_status") not in (None, "completed") for r in rows)
print(f"trials {len(rows)}, passed {sum(bool(r.get('passed')) for r in rows)}"); print("TRIALS:", "ok" if not bad else "FAIL: " + "; ".join(bad))
sys.exit(1 if bad else 0)
PY
step "B8 recovery: search complete and checked; continuing the B7 arms with next-study-7.sh (it clears STUDY_STOPPED and skips finished sets)"
exec bash official/vm/next-study-7.sh
