#!/bin/bash
# B8 addendum 4: regrade the control2 APEX trials whose judge errored when the grader key hit its API usage limit
# (Dec 11 from ~15:02 PST until the owner raised it, ~16:30). A copy of regrade-b8.sbatch (addendum 2) for fm-tasks-arm-control2:
# verifier only (harbor trials regrade); agents are not rerun; originals kept unchanged in fm-tasks-arm-control2.judge-error/.
# Runs only if the control2 set stopped on its trial check with judge errors as the only failure and its serving check passed
# (official/logs/set-$SETLOG_JOB.log). Writes official/vm/REGRADE_C2_OK when every judge in the rebuilt summary completed.
#SBATCH --job-name=fm-regrade-c2
#SBATCH --partition=vcggpu
#SBATCH --nodelist=nodevcggpu02
#SBATCH --cpus-per-task=6
#SBATCH --mem=20G
#SBATCH --time=04:00:00
#SBATCH --output=official/logs/regrade-c2-%j.log
REPO=/home/csgrad/vbork001/frontiermemory-experiment-20261024; cd "$REPO" || exit 1
JOB=fm-tasks-arm-control2; RES=$REPO/results/official; rm -f official/vm/REGRADE_C2_OK
SL=official/logs/set-${SETLOG_JOB:?}.log
grep -q "arm-control2: trial check failed" official/vm/STUDY_STOPPED || { echo "REGRADE_C2_NOT_EXPECTED: $(cat official/vm/STUDY_STOPPED 2>/dev/null)"; exit 1; }
grep "^SERVING:" "$SL" | tail -1 | grep -qx "SERVING: ok" || { echo "REGRADE_C2_NOT_EXPECTED: control2 serving check did not pass"; exit 1; }
grep "^TRIALS:" "$SL" | tail -1 | grep -qxE "TRIALS: FAIL: [0-9]+ judge not completed" || { echo "REGRADE_C2_NOT_EXPECTED: $(grep '^TRIALS:' "$SL" | tail -1)"; exit 1; }
LIST=$(python3 - "$RES/summary-$JOB.jsonl" <<'PY'
import json, sys
for r in map(json.loads, open(sys.argv[1])):
    if r.get("judge_status") not in (None, "completed"): print(f'{r["trial"]}:{r["task"].split("/")[-1]}')
PY
)
echo "trials to regrade: $(echo $LIST | wc -w): $LIST"; NL=$(echo $LIST | wc -w); [ "$NL" -ge 1 ] && [ "$NL" -le 9 ] || { echo "REGRADE_LIST_UNEXPECTED"; exit 1; }  # control2 has 9 APEX trials
source official/vm/lib.sh; vm_boot 4 12G || exit 1
G 'umask 077; cat > ~/.judge-key' < "$HOME/.config/frontiermemory/anthropic-api-key"
"${SSH[@]}" "LIST='$LIST'; JOB=$JOB"'
cd ~/official/frontiermemory; export PATH=$PWD/.venv/bin:$PATH PYTHONPATH=$HOME/official JUDGE_ANTHROPIC_KEY=$(cat ~/.judge-key); set -o pipefail
python3 -c "import fm_local.hermes_local" || { echo "REGRADE_FAILED: fm_local not importable"; exit 1; }
sudo mkdir -p jobs/$JOB.judge-error jobs/regrade-c2
for x in $LIST; do t=${x%%:*}; task=${x#*:}; echo "### $t ($task)"
  if sudo grep -q "\"c2_regrade\"" jobs/$JOB/$t/result.json && sudo grep -q "\"grading_run_status\": *\"completed\"" jobs/$JOB/$t/verifier/grade_details.json; then echo "already regraded and merged; not regraded again"; continue; fi
  [ -d jobs/$JOB.judge-error/$t ] || sudo cp -a jobs/$JOB/$t jobs/$JOB.judge-error/$t || { echo REGRADE_FAILED; exit 1; }
  for a in 1 2; do  # a second attempt only when the first produced no grade at all (e.g. docker EOF); a completed grade is never redone
    sudo rm -rf jobs/regrade-c2/rg-$t
    sudo -E env PATH=$PATH PYTHONPATH=$PYTHONPATH harbor trials regrade jobs/$JOB.judge-error/$t -p data/tasks-fm/$task -e docker --ve GRADING_MODEL=anthropic/claude-opus-5-5 --ve "ANTHROPIC_API_KEY=${JUDGE_ANTHROPIC_KEY}" --trial-name rg-$t -o jobs/regrade-c2 2>&1 | tail -3 | cut -c1-170
    sudo test -f jobs/regrade-c2/rg-$t/verifier/grade_details.json && break; echo "attempt $a produced no grade"; sleep 30
  done
  sudo python3 - jobs/$JOB/$t jobs/regrade-c2/rg-$t <<PY || { echo REGRADE_FAILED; exit 1; }
import json, shutil, sys, datetime as dt
from pathlib import Path
orig, rg = Path(sys.argv[1]), Path(sys.argv[2])
g = json.loads((rg / "verifier" / "grade_details.json").read_text())
r = json.loads((rg / "result.json").read_text())
rew = (r.get("verifier_result") or {}).get("rewards")
print("judge", g.get("grading_run_status"), "reward", rew, "exception", (r.get("exception_info") or {}).get("exception_type"))
if g.get("grading_run_status") != "completed" or not rew or r.get("exception_info"): sys.exit(1)
o = json.loads((orig / "result.json").read_text())
o["verifier_result"] = r["verifier_result"]
o["c2_regrade"] = {"from": str(rg), "at": dt.datetime.now(dt.timezone.utc).isoformat(), "original_kept_in": f"{orig.parent.name}.judge-error/{orig.name}"}
shutil.rmtree(orig / "verifier"); shutil.copytree(rg / "verifier", orig / "verifier")
(orig / "result.json").write_text(json.dumps(o, indent=2))
PY
done
sudo chown -R fm:fm jobs/$JOB jobs/$JOB.judge-error jobs/regrade-c2
echo "### key not stored in regrade outputs: $(sudo grep -rlF "$JUDGE_ANTHROPIC_KEY" jobs/regrade-c2 jobs/$JOB 2>/dev/null | wc -l)"
PYTHONPATH=$HOME/official python3 ~/official/fm_local/set_tools.py summary jobs/$JOB > ~/summary-$JOB.jsonl
echo REGRADE_DONE' 2>&1 | sed -E 's/sk-[A-Za-z0-9_-]{8,}/sk-REDACTED/g' | tee official/logs/regrade-c2-last.txt
grep -q "^REGRADE_DONE" official/logs/regrade-c2-last.txt && grep -q "key not stored in regrade outputs: 0" official/logs/regrade-c2-last.txt || { echo "REGRADE_C2_FAILED"; exit 1; }
"${SCP[@]}" "fm@127.0.0.1:summary-$JOB.jsonl" "$RES/"
"${SCP[@]}" "$REPO/official/vm/audit-set.py" fm@127.0.0.1:audit-set.py; G "cd ~/official/frontiermemory; sudo python3 ~/audit-set.py jobs/$JOB" > "$RES/audit-$JOB.txt" 2>&1
python3 -c "
import json,collections,sys; rows=[json.loads(l) for l in open(sys.argv[1])]
j=collections.Counter(r.get('judge_status') for r in rows if r.get('judge_status')); print('judge', dict(j))
sys.exit(0 if len(rows)==45 and all(r.get('judge_status') in (None,'completed') for r in rows) and j.get('completed')==9 else 1)" "$RES/summary-$JOB.jsonl" || { echo "REGRADE_C2_FAILED: summary"; exit 1; }
date > official/vm/REGRADE_C2_OK; echo REGRADE_C2_OK
