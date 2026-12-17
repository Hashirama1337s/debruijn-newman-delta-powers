#!/bin/bash
# run_zero_t2.sh -- BAR-ZERO-T2 driver (build seat, 2026-12-17; DRAFT until sealed). Two streams, at most 2 Python processes, every
# Python run under memcap 6. Stream 1: controls (Z1R, C0R, N1, GRD, NCUT, N4), then shard 0/2 of the staircase units.
# Stream 2: the three off-end runs (REFEREE-Z2 fix 3: b04:odd m=451, b14:odd m=2435, b26:odd m=19483), then shard 1/2.
# Then TABLE and the verdict. The verdict file is in the pin gate (REFEREE-Z2 fix 2). A failure in one item never stops the others (each logs START / END rc=...).
# Usage:
#   bash run_zero_t2.sh          scored run (refuses if runs/t2 already holds JSON results, or if a pin fails)
#   bash run_zero_t2.sh --dry    parse-check: pin gate, LAYOUT + coverage, and every control command with --kchecks_only (no cells,
#                                no scored result); logs to runs/t2_dry/
set -u
HERE=<LAB>/zero/t2
PY="py -3.11 <MEMCAP> 6 py -3.11 -B"
MMAX=20000
DRY=0
[ "${1:-}" = "--dry" ] && DRY=1
if [ $DRY -eq 1 ]; then OUT=$HERE/runs/t2_dry; else OUT=$HERE/runs/t2; fi
mkdir -p "$OUT/controls" "$OUT/units" "$OUT/n4"
LOG=$OUT/run.log

PINS="$HERE/zero_engine.py 123aeddf090b0c43cb73d7cceef65188f252f89a5b55c1bdcf33046f026b9abf
$HERE/zero_tables.py d08a34a63090da0c69346234cca7079f772f3dcd6c3a0d31549d47e9cd802971
$HERE/verdict_zero_t2.py 5263b0632e5e571e8c865da07556355e7473857d1289c0fe71123f64eacb3ba5
<LAB>/zero/cc/runs/t1/Z1.json caf1cc6ca85451e69c533da10a35ed1323b01c56067fedecbf29047fc4d51873
<LAB>/zero/cc/runs/t1/C0.json d975ce73a9767365ca59956fa4f96cc60a55c698b01473ea4ea3a7985899cc4f"
pinfail=0
while read -r f want; do
  got=$(sha256sum "$f" 2>/dev/null | cut -d' ' -f1)
  if [ "$got" != "$want" ]; then echo "$(date +%T) PIN FAIL $f got=${got:-absent}" >> "$LOG"; pinfail=1; fi
done <<< "$PINS"
if [ $pinfail -eq 1 ]; then echo "$(date +%T) PIN GATE FAILED" >> "$LOG"; [ $DRY -eq 0 ] && { echo "PIN GATE FAILED: no scored run"; exit 3; }
else echo "$(date +%T) PIN GATE ok (5 files)" >> "$LOG"; fi
if [ $DRY -eq 0 ] && ls "$OUT"/controls/*.json "$OUT"/units/*.json "$OUT"/n4/*.json >/dev/null 2>&1; then
  echo "runs/t2 already holds result JSONs: refusing to overwrite"; exit 3
fi

KO=""; [ $DRY -eq 1 ] && KO="--kchecks_only"
item() {   # item ID command...
  local id=$1; shift
  echo "$(date +%T) START $id $*" >> "$LOG"
  "$@" > "$OUT/$id.log" 2>&1
  echo "$(date +%T) END $id rc=$?" >> "$LOG"
}
stream1() {
  item Z1R  $PY $HERE/zero_engine.py --m 320 --eta0 19 --bud 1 --T 0.04695 --label ZERO_T2_Z1R --out $OUT/controls/Z1R.json $KO
  item C0R  $PY $HERE/zero_engine.py --m 280 --eta0 17 --bud 20 --T 0.04984 --label ZERO_T2_C0R --out $OUT/controls/C0R.json $KO
  item N1   $PY $HERE/zero_engine.py --m 320 --eta0 17 --label ZERO_T2_N1 --out $OUT/controls/N1.json $KO
  item GRD  $PY $HERE/zero_engine.py --m 2 --eta0 120 --label ZERO_T2_GRD --out $OUT/controls/GRD.json $KO
  item NCUT $PY $HERE/zero_engine.py --m 1020 --eta0 21 --xc 4 --label ZERO_T2_NCUT --out $OUT/controls/NCUT.json $KO
  if [ $DRY -eq 1 ]; then
    item LAYOUT $PY $HERE/zero_tables.py --what LAYOUT --outdir $OUT/units --mmax $MMAX
  else
    item N4 $PY $HERE/zero_tables.py --what UNITS --outdir $OUT/n4 --mmax $MMAX --units b08:0mod4 --plant dd2
    item SHARD0 $PY $HERE/zero_tables.py --what UNITS --outdir $OUT/units --mmax $MMAX --shard 0/2
  fi
}
stream2() {
  item OFF451   $PY $HERE/zero_engine.py --m 451 --eta0 19 --xc 6 --label ZERO_T2_OFF_b04odd --out $OUT/controls/OFF_b04_odd_m00451.json $KO
  item OFF2435  $PY $HERE/zero_engine.py --m 2435 --eta0 24 --xc 9 --label ZERO_T2_OFF_b14odd --out $OUT/controls/OFF_b14_odd_m02435.json $KO
  item OFF19483 $PY $HERE/zero_engine.py --m 19483 --eta0 30 --xc 12 --label ZERO_T2_OFF_b26odd --out $OUT/controls/OFF_b26_odd_m19483.json $KO
  [ $DRY -eq 1 ] && return 0
  item SHARD1 $PY $HERE/zero_tables.py --what UNITS --outdir $OUT/units --mmax $MMAX --shard 1/2
}
echo "$(date +%T) BEGIN BAR-ZERO-T2 dry=$DRY mmax=$MMAX" >> "$LOG"
stream1 & P1=$!
stream2 & P2=$!
wait $P1 $P2
if [ $DRY -eq 0 ]; then
  item TABLE $PY $HERE/zero_tables.py --what TABLE --outdir $OUT/units --mmax $MMAX
  item VERDICT $PY $HERE/verdict_zero_t2.py --rundir $OUT
  cp "$OUT/VERDICT.log" "$OUT/verdict.out"
fi
echo "$(date +%T) FINISHED BAR-ZERO-T2 dry=$DRY" >> "$LOG"
