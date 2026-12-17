#!/bin/bash
# run_symm.sh -- SYMM build seat. Run order of CC-SPEC-SYMM-v3.md section J: two streams, at most 2 engine processes, each under memcap 8.
# usage:  bash run_symm.sh OUTDIR            the scored plan (only on the lead's GO, after the seal and the pin of symm_sha256.txt)
#         bash run_symm.sh --after OUTDIR    the unscored follow-up job (route A at m = 8, route B at m = 300..306, stretch block);
#                                            run only after the verdict is printed
#         bash run_symm.sh --dry OUTDIR      parse check: every command line below is executed with --dry (argument parsing, imports,
#                                            a trivial case) and exits before any computation; the pin gate is reported, not enforced
# First real gate: the sha256 pins of symm_sha256.txt (every instrument file must match before any scored run).
# Mid-run guard (section J): a run whose first three cells project above 25 minutes writes OUTDIR/GUARD_STOP.txt; each driver and each
# stream stops before its next run when that file exists. Progress: one line per finished run in OUTDIR/stream1.log, stream2.log.
set -u
DRY=""
AFTER=0
while [ $# -gt 1 ]; do
  case "$1" in
    --dry) DRY="--dry"; shift ;;
    --after) AFTER=1; shift ;;
    *) echo "unknown option $1"; exit 2 ;;
  esac
done
if [ $# -ne 1 ]; then echo "usage: bash run_symm.sh [--dry] [--after] OUTDIR"; exit 2; fi
OUT="$1"
CC="$(cd "$(dirname "$0")" && pwd)"
MC="py -3.11 <MEMCAP> 8 py -3.11"
mkdir -p "$OUT"
export SYMM_GUARD_FILE="$OUT/GUARD_STOP.txt"

# ---------------------------------------------------------------- gate: pins
pin_gate() {
  if [ ! -f "$CC/symm_sha256.txt" ]; then
    echo "PIN GATE: symm_sha256.txt missing"; return 1
  fi
  (cd "$CC" && grep -E ' \*?(symm_engine|symm_theta|symm_controls|symm_tables|verdict_symm)\.py$| \*?run_symm\.sh$' symm_sha256.txt | sha256sum -c --quiet -)
}
if pin_gate; then
  echo "PIN GATE: OK"
else
  if [ -n "$DRY" ]; then echo "PIN GATE: not passed (dry run: reported, not enforced)"; else echo "PIN GATE FAILED: no scored run"; exit 3; fi
fi

go() {  # run one driver command unless the guard file exists; $1 = log file, rest = command
  local log="$1"; shift
  if [ -f "$SYMM_GUARD_FILE" ]; then echo "GUARD present: skipped $*" | tee -a "$log"; return 0; fi
  echo "$(date '+%H:%M:%S') START $*" >> "$log"
  "$@" $DRY >> "$log" 2>&1
  local rc=$?
  echo "$(date '+%H:%M:%S') END rc=$rc $*" | tee -a "$log"
  return 0
}

if [ "$AFTER" = "1" ]; then
  L="$OUT/after.log"
  go "$L" $MC "$CC/symm_controls.py" --item AFTER --outdir "$OUT"
  go "$L" $MC "$CC/symm_tables.py" --what AFTER_STRETCH --outdir "$OUT"
  echo "AFTER job finished"
  exit 0
fi

stream1() {
  local L="$OUT/stream1.log"
  go "$L" $MC "$CC/symm_theta.py" --out "$OUT/A0.json"
  go "$L" $MC "$CC/symm_tables.py" --what T3 --outdir "$OUT"
  go "$L" $MC "$CC/symm_tables.py" --what ENV_2_200 --outdir "$OUT"
  go "$L" $MC "$CC/symm_tables.py" --what D2_2_200 --outdir "$OUT"
}

stream2() {
  local L="$OUT/stream2.log"
  for it in A6 A4 F A1 A2 A3 B3 B4 A5a A5b B1; do
    go "$L" $MC "$CC/symm_controls.py" --item $it --outdir "$OUT"
  done
  go "$L" $MC "$CC/symm_tables.py" --what T1 --outdir "$OUT"
  go "$L" $MC "$CC/symm_controls.py" --item B5 --outdir "$OUT"
  go "$L" $MC "$CC/symm_controls.py" --item B6 --outdir "$OUT"
  go "$L" $MC "$CC/symm_tables.py" --what ENV_4_20000 --outdir "$OUT"
  go "$L" $MC "$CC/symm_tables.py" --what D2_4_20000 --outdir "$OUT"
  go "$L" $MC "$CC/symm_controls.py" --item B7 --outdir "$OUT"
  go "$L" $MC "$CC/symm_controls.py" --item B2 --outdir "$OUT"
}

stream1 &
P1=$!
stream2 &
P2=$!
wait $P1
wait $P2
go "$OUT/final.log" $MC "$CC/symm_tables.py" --what PERDEGREE --outdir "$OUT"
go "$OUT/final.log" $MC "$CC/verdict_symm.py" --outdir "$OUT"
echo "run_symm.sh finished; verdict in $OUT/final.log and $OUT/verdict_symm.json"
