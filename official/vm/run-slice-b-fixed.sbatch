#!/bin/bash
# Slice B rerun with the routing fix (ee0262a): three new writer sessions (B-4, B-5, B-6) with the fixed learn-plus
# writer, then the same slice as run-slice.sbatch (same 6 tasks x 1 attempt per session, normal loading, LocalHermes)
# on their notes. Only hermes_learn_plus.py differs from the B-1..B-3 code (code-e7ff3ef).
#SBATCH --job-name=fm-slice-bfix
#SBATCH --partition=vcggpu
#SBATCH --nodelist=nodevcggpu02
#SBATCH --gres=gpu:2
#SBATCH --cpus-per-task=12
#SBATCH --mem=64G
#SBATCH --time=1-12:00:00
#SBATCH --output=/home/csgrad/vbork001/fm-extract-20261116/learnplus/slice/slice-bfix-%j.log
REPO=/home/csgrad/vbork001/frontiermemory-experiment-20261024
cd "$REPO" || exit 1
CODE=/home/csgrad/vbork001/fm-learnplus-env/code-ee0262a
sha256sum -c --quiet "$CODE.sha256" || { echo "CODE_SHA_MISMATCH"; exit 1; }
for ID in B-4 B-5 B-6; do
  echo "=== $(date +%m-%d\ %H:%M:%S) writer $ID"
  COND=B ID=$ID CODE=$CODE bash followup/learn-plus/bcc/writer-session.sbatch
  rc=$(cat /home/csgrad/vbork001/fm-extract-20261116/learnplus/sessions/$ID/exit_code 2>/dev/null)
  [ -f /home/csgrad/vbork001/fm-extract-20261116/learnplus/sessions/$ID/memory/MEMORY.md ] || { echo "WRITER_NO_MEMORY $ID exit=$rc"; exit 1; }
done
ORDER="B-4 B-5 B-6" PREFIX=fm-slice-bfix SKIP_E2E=1 bash official/vm/run-slice.sbatch
