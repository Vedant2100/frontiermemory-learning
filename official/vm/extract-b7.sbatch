#!/bin/bash
# Read-only (B7 comparisons): boot the finished guest on its node, print per-trial hidden-test partial credit for the three
# B7 arms and per-trial search-tool call counts (counts only, no text) for search and searchnotes, power off. CPU only.
#SBATCH --job-name=fm-extract-b7
#SBATCH --partition=vcggpu
#SBATCH --nodelist=nodevcggpu02
#SBATCH --cpus-per-task=3
#SBATCH --mem=10G
#SBATCH --time=00:30:00
#SBATCH --output=official/logs/extract-b7-%j.log
source official/vm/lib.sh; vm_boot 2 6G || exit 1
echo EXTRACT_BEGIN
G 'sudo python3 - extract /home/fm/official/frontiermemory/jobs fm-tasks-arm-search fm-tasks-arm-control2 fm-tasks-arm-searchnotes' < scripts/partial_credit.py
echo EXTRACT_END
echo TOOLS_BEGIN
G 'sudo python3 -' <<'PY'
import glob, json, os
for job in ("fm-tasks-arm-search", "fm-tasks-arm-searchnotes"):
    for t in sorted(glob.glob(f"/home/fm/official/frontiermemory/jobs/{job}/*__*/")):
        p = os.path.join(t, "agent", "fm-sessions-metrics.json")
        try:
            m = json.load(open(p)); out = {"calls": m.get("calls"), "errors": m.get("errors")}
        except Exception as e:
            out = {"calls": None, "errors": None, "missing": type(e).__name__}
        print(json.dumps({"job": job, "trial": os.path.basename(t.rstrip("/")), **out}))
PY
echo TOOLS_END
vm_stop; trap - EXIT
