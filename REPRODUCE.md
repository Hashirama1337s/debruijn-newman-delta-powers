# REPRODUCE

## In plain words
Every number in README.md, paper.md and `data/` comes from a result file under `reproduce/`, written by the three sealed
runs. The quick steps below check every shipped lab file against its hash, rebuild the per-degree data and every table
from those result files (with an assert per printed number), and redraw the figures. They take seconds. The full
recomputation reruns the engines (about 92 minutes and about an hour) and is described at the end.

Requirements: Python 3.11. Quick steps: standard library and matplotlib 3.x. Full runs: python-flint 0.9.0 (Arb),
mpmath 1.3.0, bash. Run from the repository root.

| step | command | what it reproduces | expected output | time |
|---|---|---|---|---|
| 0 | `python tools/check_pins.py` | every shipped lab file against its pin (path-patched copies restored in memory), the patch table, MANIFEST.sha256 | last line `check_pins: ALL MATCH` | seconds |
| 1 | `python tools/build_data.py --check` | `data/delta_powers_c.csv`, `data/headline.json` and the tables in README.md and paper.md, rebuilt from the result files | `OK` on every line, last line `... files match` | seconds |
| 2 | `python figures/make_figures.py` | `figures/dial_ladder.svg`, `figures/rate_ratio.svg` | byte-identical SVGs | seconds |

A clean-room check: copy the repository to a fresh folder, delete `data/` and `figures/*.svg`, run steps 1 (without
`--check`) and 2, and compare the hashes with MANIFEST.sha256.

## The result files read by step 1

| file | written by | holds |
|---|---|---|
| `reproduce/symm/cc/runs/main/final.log` | `verdict_symm.py` (first run) | the scored verdict, with the balls for m = 1..16 (height 17 and 12) |
| `reproduce/symm/cc/runs/main/D_perdegree.json` | `symm_tables.py --what PERDEGREE` | per-degree balls for m = 17..280 and P_m for m = 1..300 |
| `reproduce/zero/cc/runs/t1/verdict_zero_t1.json` | `verdict_zero_t1.py` (wall test) | the points past the wall and the must-fails |
| `reproduce/zero/t2/runs/t2/units/T2_table.json` | `zero_tables.py --what TABLE` (rate run) | per-degree balls for m = 281..20000 |
| `reproduce/zero/t2/runs/t2/verdict_zero_t2.json` | `verdict_zero_t2.py` | the rate run verdict |

## Full recomputation

The shipped drivers name three lab folders through placeholders (PATCHES.md). Restore them first, or edit the paths
to your own folders: `python tools/pathpatch.py restore reproduce` puts the original strings back (lab folders that will
not exist on your machine; replace `<MEMCAP>` by plain `python` on your machine and `<LAB>` by the absolute path of
`reproduce/`).

- **First run (seal d3c2583aa5).** `cd reproduce/symm/cc && bash run_symm.sh` (it ends by running `verdict_symm.py --outdir runs/main`).
  About 92 minutes, under 1 GB. The engine checks its own files against `symm_sha256.txt` and writes the combined hash
  07720b67f8e2a47a808ec24e5eb46e8f56371c7e3b75c48f5ec297ae30bbd3fd into every result (the sha256 of the sorted
  'name:sha' lines of that file; see `instrument_sha()` in `symm_engine.py`). Note: `symm_controls.py` and `run_symm.sh`
  are shipped path-patched; restore them before a run or their hashes will not match.
- **Wall test (seal 91bf8e4867).** `cd reproduce/zero/cc && bash run_zero_t1.sh`, then `python verdict_zero_t1.py`.
  Minutes. It calls the first run's engine unchanged.
- **Rate run (seal d4cbbd0c54).** `cd reproduce/zero/t2 && bash run_zero_t2.sh`. About an hour with two processes,
  under 1 GB; it writes about 120 MB of per-unit files and then `units/T2_table.json` and the verdict. Its scorer needs
  the wall test's `Z1.json` and `C0.json` (pinned in `verdict_zero_t2.py`), which the wall test writes.
- **The law on m = 2..280.** `cd reproduce/symm/cc/runs/main && python ../../../../zero/release_checks/lawcheck.py D_perdegree.json`
  (needs the first run's `T1_m*.json` in that folder; output as in `lawcheck_2_280.out`). `tools/build_data.py`
  checks the same law from the shipped files.
- **Release gate of the rate run.** `reproduce/zero/release_checks/BLIND-T2-COMPARE.md` records the float
  recomputation at m = 1023 and 19999 (the gate sealed in `BAR-ZERO-T2.md`); the recomputing seat's programs are not
  shipped. Not rigorous and not blind: that seat saw the p1 values and the c-range printed in the amendment.

Not shipped: the per-cell result files of the three runs (about 190 MB), the independent seat's programs and report,
the referee reports and the prior-art search logs.
