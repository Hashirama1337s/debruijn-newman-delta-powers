#!/bin/bash
# run_zero_t1.sh -- BAR-ZERO-T1 driver (build seat, 2026-12-17). The sealed SYMM engine is called UNCHANGED, in place.
# Order: C0, N1 (controls first), Z1, Z2, Z3, Z4, N2, N3, N4. One process at a time, every Python run under memcap 4.
# Per-item failures never stop the driver: each item logs START / END rc=... to runs/t1/run.log and the next item runs.
# Usage:
#   bash run_zero_t1.sh                      scored run (refuses if runs/t1 already holds a result JSON, or if a pin fails)
#   bash run_zero_t1.sh --dry                parse-check every command up to the first line of E(): no computation, no result file
#   bash run_zero_t1.sh --dry --plant-driver-error Z2
#                                            planted driver error: item Z2 gets an argument argparse must refuse; the log must
#                                            show Z2 END rc!=0 and every other item still START/END (sealed-test rule 9)
set -u
HERE=<LAB>/zero/cc
ENG=<LAB>/symm/cc/symm_engine.py
SYMM=<LAB>/symm/cc
PY="py -3.11 <MEMCAP> 4 py -3.11"
OUT=$HERE/runs/t1
DRY=0
PLANT=""
while [ $# -gt 0 ]; do
  case "$1" in
    --dry) DRY=1 ;;
    --plant-driver-error) PLANT="$2"; shift ;;
    *) echo "unknown option $1"; exit 2 ;;
  esac
  shift
done
if [ $DRY -eq 1 ]; then LOGDIR=$HERE/runs/t1_parsecheck; else LOGDIR=$OUT; fi
mkdir -p "$LOGDIR"
LOG=$LOGDIR/run.log
ITEMS="C0 N1 Z1 Z2 Z3 Z4 N2 N3 N4"

args_for() {
  case "$1" in
    C0) echo "--m 280 --eta0 17 --bud 20 --T 0.04984" ;;
    N1) echo "--m 320 --eta0 17" ;;
    Z1) echo "--m 320 --eta0 19 --bud 1 --T 0.04695" ;;
    Z2) echo "--m 453 --eta0 20 --bud 1 --T 0.03571" ;;
    Z3) echo "--m 320 --eta0 35/2 --bud 8 --T 0.04451" ;;
    Z4) echo "--m 320 --eta0 513/20 --bud 1/20 --T 0.05824" ;;
    N2) echo "--m 453 --eta0 35/2" ;;
    N3) echo "--m 453 --eta0 17" ;;
  esac
}

# ------------------------------------------------------------------ pin gate (sealed instrument + inherited controls, BAR "Pins")
PINS="$SYMM/symm_engine.py bd20672c42199d6b86ad2e5c5b812e938b15b723ff72a33353a837ef2706c737
$SYMM/symm_theta.py 120c5ea49b1a630e22f5c9d1bb24a5f1aad081f3eabcbff3a8d9ef3e602918b3
$SYMM/symm_controls.py 3c8f600719a52ed54a9447fa3a575135e7cfcbb5c97af15ae7889148a1bbac73
$SYMM/symm_tables.py 07cfad14f8be4eabe42c409117d6bc1e468c517818297b82436f6f56647ed4b9
$SYMM/verdict_symm.py 3e2434578acb549ff9dc160d04ab9786cce71af39657d5e9dc46c485cdfdf6c3
$SYMM/run_symm.sh 5d88e7c39be3c2ac38bac421e11d3e3bcac12b93079c9925bcdaf8717a2b1d73
$SYMM/runs/main/final.log cb7aa6c54a362ba3e0816ec85956710f66d42fe7605a9d7d05ee99b4093f69f4
$SYMM/runs/main/verdict_symm.json 0594bf986c7b5471f04da1882dba3f268ef4a3ef7febefeecbb6abd0f54e4b1a
$SYMM/runs/main/A6.json accdac0918e3aaef7b373c161f743b79601f5ad23fc385c661309dae89a81f2c
$SYMM/runs/main/B2_m320.json 7b2365a54e07636323b05b45c56c31a7d1eb5719650f75f81bc0cac0a1d77874
$SYMM/runs/main/ENV_m280.json e7ec9f4a2028f09ee3131e71d6424bf88cf3e1a25de06421f804f3a48b4c2a9c
$SYMM/runs/main/D_perdegree.json 9a5938acd15668570177382739a2129c8b2ed48b22861d36fd45363574f3380d"
pinfail=0
while read -r f want; do
  got=$(sha256sum "$f" 2>/dev/null | cut -d' ' -f1)
  if [ "$got" != "$want" ]; then echo "$(date +%T) PIN FAIL $f got=${got:-absent}" >> "$LOG"; pinfail=1; fi
done <<< "$PINS"
if [ $pinfail -eq 1 ]; then
  echo "$(date +%T) PIN GATE FAILED" >> "$LOG"
  if [ $DRY -eq 0 ]; then echo "PIN GATE FAILED: no scored run"; exit 3; fi
else
  echo "$(date +%T) PIN GATE ok (12 files)" >> "$LOG"
fi
if [ $DRY -eq 0 ] && ls "$OUT"/*.json >/dev/null 2>&1; then
  echo "runs/t1 already holds result JSONs: refusing to overwrite (move them away first)"; exit 3
fi

# ------------------------------------------------------------------ items
run_item() {
  local id=$1 cmd
  if [ "$id" = "N4" ]; then
    cmd="$PY $HERE/n4_plant_t1.py --label ZERO_T1_N4 --out $OUT/N4.json"
    [ $DRY -eq 1 ] && cmd="$cmd --dry"
    [ "$PLANT" = "N4" ] && cmd="$cmd --no-such-option"
  else
    local a
    a="$(args_for "$id") --label ZERO_T1_$id --out $OUT/$id.json"
    [ "$PLANT" = "$id" ] && a="$a --m not_an_integer"
    if [ $DRY -eq 1 ]; then cmd="$PY $HERE/parsecheck_t1.py $ENG $a"; else cmd="$PY $ENG $a"; fi
  fi
  echo "$(date +%T) START $id $cmd" >> "$LOG"
  $cmd > "$LOGDIR/$id.log" 2>&1
  local rc=$?
  echo "$(date +%T) END $id rc=$rc" >> "$LOG"
  if [ $DRY -eq 1 ]; then grep -h "PARSECHECK\|error\|Error" "$LOGDIR/$id.log" | sed "s/^/    $id: /" >> "$LOG"; fi
}

echo "$(date +%T) BEGIN BAR-ZERO-T1 dry=$DRY plant=${PLANT:-none}" >> "$LOG"
for id in $ITEMS; do
  run_item "$id"
  if [ "$id" = "N1" ] && [ $DRY -eq 0 ]; then
    # informational early look at the two controls (the scored verdict is the one at the end)
    $PY $HERE/verdict_zero_t1.py --rundir "$OUT" 2>&1 | grep -E "^(C0|N1) " | sed "s/^/    EARLY CONTROL LOOK (informational): /" >> "$LOG"
  fi
done
if [ $DRY -eq 0 ]; then
  echo "$(date +%T) START verdict" >> "$LOG"
  $PY $HERE/verdict_zero_t1.py --rundir "$OUT" > "$OUT/verdict.out" 2>&1
  echo "$(date +%T) END verdict rc=$?" >> "$LOG"
fi
echo "$(date +%T) FINISHED BAR-ZERO-T1 dry=$DRY" >> "$LOG"
