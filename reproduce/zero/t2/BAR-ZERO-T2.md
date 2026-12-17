# BAR-ZERO-T2: the certified rate staircase, Lambda(Sym^m Delta) <= 2 log2(m)/m for 281 <= m <= 20000

Build seat, 2026-12-17. Sources: zero/proof/DESIGN-ZERO-v1.md (2.4, 1.3, 6), zero/referee/REFEREE-Z1.md, zero/cc/BAR-ZERO-T1.md (sealed 91bf8e4867, HOLD), zero/t2_speed/SPEEDUP-ZERO.md (plan A, adopted by the lead), zero/t2/LEMMA-ZERO-amend1.md, zero/referee/REFEREE-Z2.md (pre-seal fixes 1-8 applied; draft kept as BAR-ZERO-T2-draft.md). The lead seals. No scored point has been run.

## In plain words

T1 showed that the wall near m = 300 was caused by the fixed listening height: in the degrees tested so far (T1: m = 280-453; DEV here: up to 20001), raising the seat by log2(m) keeps the noise the same size. T2 turns that into a staircase. For every degree m from 281 to 20000, the seat is the lowest quarter-step above log2(m+1) + 1, and the method must certify a bound on the heat dial. The claimed shape is "seat height over degree", which here is at most 2 log2(m)/m: about 0.0014 at m = 20000.

How it can fail:
- any certified check fails in any of 81 envelope runs or 19,720 per-degree rows;
- the error budget is exceeded anywhere;
- a single degree is missing.
The controls must also behave:
- two T1 runs must be reproduced ball for ball;
- the old height must still fail at m = 320;
- the old cut (x_c = 4) must fail at m = 1020;
- a planted coefficient error must be visible;
- the new guard must refuse a bad height.

The c values themselves are not evidence: each is a closed form of (P_m, budget, height). The evidence is that every check passes at every degree, plus the controls and the K-law consistency check.

**Not claimed:** anything beyond m = 20000; a uniform budget; that c_m tends to 0 (T3). The sealed method stops near m = 8.5e4 (K7).

## Instrument

- **Engine:** zero/t2/zero_engine.py, sha 123aeddf090b0c43cb73d7cceef65188f252f89a5b55c1bdcf33046f026b9abf. It is a copy of the sealed symm/cc/symm_engine.py (bd20672c...) with four marked diffs (BUILD-NOTES-T2.md "Engine diff list"): bookkeeping, the moving cut for m >= 451, the domain guard, and the status flag. Route B, method U, 384 cells plus block S, 256-bit Arb.
- **Driver:** zero/t2/zero_tables.py, sha d08a34a63090da0c69346234cca7079f772f3dcd6c3a0d31549d47e9cd802971. It runs:
  - one envelope per unit, at the unit's largest member m_K;
  - per-degree arithmetic for every member, from plan-A running sums, guarded at both unit ends against direct engine values.
- **Lemma:** [LS] = symm/cc/lemma-symm-sealed.md, as amended by LEMMA-ZERO-amend1.md:
  - A1: x_c is an integer >= 2, with the cut rule for m >= 451;
  - A2: the domain guard;
  - A4: the staircase units, with K2-K7 at the envelope level and the running sums.
  A1 and A4 are PROVED there, pending a referee.
- **Schedule (exact integers):**
  - sigma1(m) = q/4, where q = ((m+1)^4 - 1).bit_length() + 4, i.e. the least multiple of 1/4 that is >= log2(m+1) + 1;
  - eta0 = (q - 2)/2;
  - (x_c, N0) = (4, 20000) for m <= 450, and (max(4, m.bit_length() - 3), 20000) for m >= 451.
- **Units:**
  - a block is a maximal run of consecutive m with the same sigma1 and the same (x_c, N0);
  - a unit is a block crossed with a class (odd, 0 mod 4, 2 mod 4);
  - the range [281, 20000] has 27 blocks, b00..b26, and 81 units, and b26 is truncated at 20000.
  - Coverage is an exact check: every m appears exactly once, m <= m_K, same class, same height, same cut, c >= 3 and h/2 < 30 in every unit (dev LAYOUT: pass).

## Scored items

Conventions as in T1:
- "A < B" means UP(A) < LO(B);
- "in [lo, hi]" means the whole ball lies inside;
- a missing key is FAIL;
- a crash is VOID.

### Points

- **ENV (81 envelopes).** For each unit, the file units/ENV_<unit>_m<mK>.json must satisfy all of the following:
  - completed is True and exceptions == [] (otherwise VOID);
  - per-file shas equal the pins;
  - plants == {};
  - inputs equal (m_K, eta0, x_c, N0, B, U, all cells, not kchecks_only), from the verdict's own layout;
  - status_ok True and domain_guard pass;
  - K1-K7 present and all_pass;
  - D0 passes;
  - cells are exactly 0..383, plus block S;
  - G1_all_cells, D1_all_cells, blockS_G1, blockS_D1, R0 and radius_rule_pass are all True;
  - e_G, e_D and S0max are present and pass the radius rule.
- **PTS (every m in [281, 20000]).** For each unit, the file units/PD_<unit>.json must satisfy:
  - not crashed (otherwise the unit's rows are VOID, and so are the rows of a crashed envelope);
  - shas, plants == {} and members equal to the verdict's layout;
  - rs_guard pass (direct engine values at both unit ends agree with the running sums).

  For each row m, all of the following must hold:
  - status_ok, K1 (six items), guard, R0, L1, L2, L3, F2, F5, c >= 3 and radius_ok are all True;
  - eta0, x_c and N0 equal the verdict's own rule;
  - env_mK equals the unit's m_K, and Bud = "6";
  - the verdict recomputes e_L = UP(e_G^env) + UP(e_D^env) + e_R(m); it must meet the row's e_L, and UP(e_L) <= 6;
  - the verdict recomputes cval = pull(P_m, 6, eta0(m)) from the row's P; it must meet the row's cval, and both must be < T(m) = 2 log2(m)/m (computed in Arb);
  - at EVERY m, the verdict recomputes P_m from its own digamma prefix sums (per unit, one class, one height) and it must meet the row's P; a missing P is a FAIL (REFEREE-Z2 recommendation; the interior rows no longer rest only on the guarded running sums).
- **COV.** Every m in [281, 20000] is covered exactly once.
- **RATE.** max over m of UP(c_m) * m/log2(m) <= C_RATE = 1.92.
  - Closed-form maximum: 1.91423 at m = 19483, a block start.
  - The clean asymptote is 2 (DESIGN-ZERO 2.2: c_m ~ 2 log2(m)/m).
  - C_RATE was derived from the closed form with 0.3 percent headroom. Given PTS it is arithmetic, not a separate test.

Thresholds from the closed form (no integrals; dev/sweep_*.out, dev/closed_form_blocks_20000.out):
- min T/c = 1.0448, at m = 19483;
- T/c = 1.1604 at m = 281 and 1.0519 at m = 9741.

The real margin is the budget: e_L = 3.72-3.73 against Bud 6 at K = 1 (DEV b08, b14), which is 38 percent headroom.

### Controls (stream 1 runs them first)

- **Z1R, C0R: exact replays of T1.**
  - Runs: zero_engine.py at (320, 19, Bud 1, T 0.04695) and at (280, 17, Bud 20, T 0.04984).
  - Every key and ball must be character-identical to the sealed T1 files zero/cc/runs/t1/Z1.json (caf1cc6c...) and C0.json (d975ce73...), whose shas are checked first.
  - Ignored: label, hashes, timings, versions, and the copy's new keys.
  - status_ok must be True.
  - DEV build evidence: both EXACT (14549 and 14529 leaves, 0 differences; replay/REPLAY.out).
- **N1: fixed height 17 at m = 320 must fail.** zero_engine at (320, 17), cut 4. All of the following must hold:
  - K all_pass;
  - the cell-383 S0 equals the sealed B.2 ball [1.087457446704978383855002591913195952282 +/- 1.40e-40];
  - D1_fail_cells is exactly 339..383;
  - blockS_D1 is True;
  - D1_all_cells is False;
  - status_ok is False;
  - there is no e_L, cval or L1.
- **NCUT: the old cut must fail far out.** zero_engine at (1020, 21, x_c = 4 forced). All of the following must hold:
  - plants == {"tail_rule_broken": True};
  - K all_pass;
  - LO(S0) > 1 at cells 0 and 383;
  - D1_all_cells is False;
  - status_ok is False;
  - there is no e_L, cval or L1.

  This tests amendment A1: the moving cut is necessary. DEV twin at m = 1016 (the easier side): S0 = 8.4e4 at cell 0 and 1.45e11 at cell 383.
- **GRD: the guard must refuse.** zero_engine at (2, 120), where sigma1 = 121/2 and h/2 = 61/2 >= R = 30. All of the following must hold:
  - completed, with no exception;
  - stopped begins "REFUSED by domain guard";
  - status_ok is False;
  - domain_guard pass is False;
  - there are no cells and no results.

  DEV plant: as required (dev/PLANT_guard_m2_eta120.json).
- **N4: planted coefficients dd2.** The envelope of unit b08:0mod4 (m_K = 1020) is run with plants {"dd2": True} (driver `--plant dd2`, output n4/). Both of the following must hold:
  - K all_pass;
  - UP(S0max) < 0.02 <= LO(S0max) of the honest b08:0mod4 envelope.

  If the honest envelope is unavailable, N4 is VOID. DEV: honest S0max = 0.7649. The referee's DEV run at the exact scored configuration (b08:0mod4, m = 1020, dd2) gave planted S0max [0.0010651527611810988...], status_ok True, 40/40 rows (POST HOC).
- **OFFEND: off-end control (D.2 analogue of the sealed parent spec, REFEREE-Z2 fix 3).** Full engine runs (no budget, no T) at the SMALLEST member of three units, at the unit's height and cut:
  - b04:odd, m = 451 (eta0 19, x_c 6; m_K = 511);
  - b14:odd, m = 2435 (eta0 24, x_c 9; m_K = 2895);
  - b26:odd, m = 19483 (eta0 30, x_c 12; m_K = 19999).

  Files controls/OFF_<unit>_m<m>.json. Each must be uncrashed (else VOID), carry the pins, plants {}, inputs = the verdict's layout, K all_pass and status_ok True. Per cell 0..383 and block S: UP(EG), UP(ED), UP(S0) <= UP(same quantity in the unit's envelope) + 1e-30. An unavailable envelope makes OFFEND VOID. This is the empirical check of A4 at the new cuts; the proof does not need it. DEV (POST HOC, b08:odd m = 861 vs m_K = 1023): inside in every cell, largest UP(off) - UP(env) = -9.6e-9 (EG, cell 0).

### Consistency checks (scored, but not predictions)

- **KLAW: the K-law far in m, a CONSISTENCY CHECK.** The leading term of S0 is d_d(2) 2^-sigma1 = 2^-K by construction (REFEREE-Z1 item 5), so agreement with one curve in K is close to arithmetic; it checks that nothing else in S0 moves with m.
  - For each envelope, K = sigma1 - log2(m_K + 1), computed in Arb.
  - S0max must lie inside f(K) +/- 0.04. Here f is piecewise linear through the design's float table (K, S0) = (1, 0.78), (1.25, 0.62), (1.5, 0.49) (DESIGN-ZERO 1.1, seen at m = 320).
  - Statement: one curve in K serves m from 300 to 20000.
  - DEV (POST HOC):
    - 0.7669 at m = 1023, K = 1.000;
    - 0.7631 at m = 2895, K = 1.000;
    - cell 383 = 0.6264 at m = 19999 and 0.6265 at m = 20001 (cell 383 IS S0max in all 10 DEV envelopes), K = 1.2122, against f(1.2122) = 0.6442 (deviation -0.018).
  - The drift is downward and slow. The band stays at +/- 0.04 (REFEREE-Z2 fix 4: widening it after seeing the data would only soften it); smallest DEV margin 0.022.
- **NULL: the theory-free null.**
  - It is the power law through the certified T1 HOLD values Z1 (320, 0.0469442116) and Z2 (453, 0.0357043529), with exponent alpha = 0.7874.
  - It predicts c_20000 = 0.00181.
  - PASS if the certified c_20000 < 0.95 x null. Closed form: c_20000 = 0.001365, which is 25 percent below.

  Honest label: given PTS, this gap follows from the closed form (c ~ eta0/m with eta0 ~ 2 log2 m), so it is not separate evidence. What the null really loses to is PTS itself: a null with no rising height has no reason for the noise to stay flat over two decades in m.

## Theory-free null, with numbers

| m | null c (power law through Z1, Z2) | closed-form c_m (Bud 6) | T(m) = 2 log2(m)/m |
|---|---|---|---|
| 1000 | 0.01914 | 0.01791 | 0.01993 |
| 3000 | 0.00806 | 0.00718 | 0.00770 |
| 10000 | 0.00312 | 0.00252 | 0.00266 |
| 20000 | 0.00181 | 0.00136 | 0.00143 |

The null and the staircase differ by 6.4 percent at m = 1000 (11 percent at 3000, 25 percent at 20000; dev/check_numbers.out), so at those degrees the c values carry no weight. They separate only by the top of the range, and even then, through the closed form.

## Dev twins at the HARD end (rules 14 and 16; DEV, unscored; dev/twins/)

In each unit the hardest scored point for the envelope quantities (e_G, e_D, S0) is its largest member m_K, which has the smallest K; for L3 (the margin T/c) the hardest point is the smallest member, i.e. the block start (the minimum T/c always sits at a block start). Blocks whose top has K = 1 exactly (m_K = 2^k - 1) are the hardest of all. For each such block, a twin was run at m = 2^k + 1, at that block's height and cut, so its K is just below 1 and below every scored K. A twin past the top was run at m = 20001. Budget 6. Results:

| twin m | twin of block | height eta0 | cut x_c | K | status | S0max | e_L (Bud 6) | seconds |
|---|---|---|---|---|---|---|---|---|
| 513 | b04 (451..511) | 19 | 6 (forced) | 0.9944 | OK, K pass, L1 | 0.77667 | 3.9008 | 26 |
| 1025 | b08 (861..1023) | 21 | 7 (forced) | 0.9972 | OK, K pass, L1 | 0.76894 | 3.7665 | 31 |
| 2049 | b12 (..2047) | 23 | 8 (forced) | 0.9986 | OK, K pass, L1 | 0.76496 | 3.7291 | 41 |
| 4097 | b16 (..4095) | 25 | 9 (forced) | 0.9993 | OK, K pass, L1 | 0.76327 | 3.7488 | 60 |
| 8193 | b20 (..8191) | 27 | 10 (forced) | 0.9997 | OK, K pass, L1 | 0.76303 | 3.8057 | 97 |
| 16385 | b24 (..16383) | 29 | 11 (forced) | 0.9998 | OK, K pass, L1 | 0.76377 | 3.8893 | 168 |
| 20001 | past the top (b26 rule) | 30 | 12 (rule) | 1.212 | OK, K pass, L1 | 0.62650 | 1.9396 | 200 |

All seven twins are certified, with the full cell set and every flag true. The twins carry plants {DEV, tail_rule_broken} except m = 20001, which carries {DEV}; the engine's status_ok does not look at plants, but the verdict requires plants == {}.
The hard end is healthy: at K just below 1, S0max stays between 0.763 and 0.777 from m = 513 to 16385, and e_L stays between 3.73 and 3.90. That leaves at least 35 percent headroom against Bud 6.
e_L rises slowly at the top (3.81 at 8193, 3.89 at 16385). The rise comes from e_R and e_G, not S0. It is worth watching if M_max is ever pushed past 2e4.

The hard side of NCUT: m = 1016 (above). The hard side of the replays: they are exact regressions and need no twin.

## Verdict semantics

- Each item scores PASS, FAIL or VOID.
  - A file that is absent or unreadable, or any required key that is absent: FAIL.
  - completed not True, or a non-empty exceptions list: VOID.
  - Any scorer exception inside an item is caught and makes that item VOID (selftest case "unparsable P").
  - If a FAIL and a crash occur in the same item, FAIL wins.
  - RATE and NULL follow PTS: VOID if PTS is VOID. KLAW is VOID if an envelope crashed and nothing else failed.
- **Overall: three sealed values (REFEREE-Z2 fix 1).** Items: Z1R, C0R, N1, NCUT, GRD, N4, OFFEND, ENV, PTS, COV, RATE, KLAW, NULL.
  - **HOLD:** every item PASS.
  - **FAILED:** any item FAIL.
  - **VOID:** no item FAIL and at least one VOID.
- **Re-run rule (sealed):** after a VOID, only the crashed items may be re-run, with the same pins (the run script's pin gate), and every re-run is logged in runs/t2/run.log. Nothing else is re-run and no literal moves. There is no lead's choice after the data.
- Group lines (for information):
  - CONTROLS: Z1R, C0R, N1, NCUT, GRD, N4, OFFEND;
  - POINTS: ENV, PTS, COV, RATE;
  - CONSISTENCY CHECKS: KLAW, NULL.
- The verdict re-implements the following itself: the height rule, the cut rule, the units, T(m), the pull closed form, and P_m at every m (digamma prefix sums). It imports neither the engine nor the driver. Engine cell indices are strings in the JSON; the verdict normalises them to integers (a format bug of the first verdict, found by the real-format smoke test dev/verdict_realformat_smoke.out, which scores the DEV b08/b14 files: Z1R, C0R, GRD, ENV, OFFEND, PTS and KLAW PASS on real output; N1 content passes).
- **Selftest** (`verdict_zero_t2.py --selftest`, memcap 4, selftest_verdict_t2.out; its first line prints the verdict sha 5263b0632e5e571e8c865da07556355e7473857d1289c0fe71123f64eacb3ba5): **SELFTEST PASS**, 22 cases on a synthetic set with M_max = 330 and real P_m.
  - The clean set scores HOLD.
  - Plants, each scored as required:
    - missing key (row L1) → PTS FAIL;
    - wrong cval → FAIL;
    - wrong P → FAIL;
    - per-degree crash → PTS VOID, overall VOID;
    - envelope crash → ENV VOID and PTS VOID, overall VOID;
    - missing PD file → PTS FAIL and COV FAIL;
    - envelope plant → ENV FAIL;
    - running-sum guard failed → PTS FAIL;
    - scorer crash (unparsable P) → PTS VOID and COV VOID, overall VOID;
    - wrong interior P (+1e-20) with a matching cval → PTS FAIL (only the per-m P recompute sees it);
    - off-end cell ED above the envelope → OFFEND FAIL;
    - off-end run crashed → OFFEND VOID, overall VOID;
    - off-end file absent → OFFEND FAIL;
    - blind N4 → FAIL;
    - N1 ball off in the 40th digit → FAIL;
    - NCUT carrying a cval → FAIL;
    - Z1 replay with e_L off by 1e-40 → FAIL;
    - silent guard → GRD FAIL;
    - C_RATE = 1.0 → RATE FAIL;
    - S0max off the K-law → KLAW FAIL;
    - NULL at 0.95 with M_max = 330 → NULL FAIL (so the null can fail).
  - The clean set uses NULL fraction 0.97, because at M_max = 330 the null and the staircase are only 3.7 percent apart. That value is a selftest-only literal; the sealed value is 0.95 at M_MAX.

## Sealed comparators (literals of verdict_zero_t2.py)

- Pins:
  - zero_engine.py 123aeddf090b0c43cb73d7cceef65188f252f89a5b55c1bdcf33046f026b9abf;
  - zero_tables.py d08a34a63090da0c69346234cca7079f772f3dcd6c3a0d31549d47e9cd802971;
  - the verdict itself: verdict_zero_t2.py 5263b0632e5e571e8c865da07556355e7473857d1289c0fe71123f64eacb3ba5 (pinned by the run script's gate and printed by the selftest).
- M_LO = 281, M_MAX = 20000, BUD = "6", C_RATE = "1.92", 384 cells.
- T1 pins: Z1.json caf1cc6ca85451e69c533da10a35ed1323b01c56067fedecbf29047fc4d51873, with args (320, "19", "1", "0.04695"); C0.json d975ce73a9767365ca59956fa4f96cc60a55c698b01473ea4ea3a7985899cc4f, with args (280, "17", "20", "0.04984").
- N1 (320, "17", 4, 20000): cell-383 S0 [1.087457446704978383855002591913195952282 +/- 1.40e-40]; D1 fails exactly at 339..383.
- NCUT (1020, "21", 4, 20000), plants {"tail_rule_broken": True}, cells 0 and 383. GRD (2, "120").
- N4: unit b08:0mod4, UP(S0max) < 0.02.
- OFFEND: units b04:odd, b14:odd, b26:odd (smallest members 451, 2435, 19483); tolerance 1e-30.
- KLAW: points (1, 0.78), (1.25, 0.62), (1.5, 0.49); tolerance 0.04 (f(1.2122) = 0.6442).
- NULL: (320, 0.0469442116) and (453, 0.0357043529); fraction 0.95.

## Run (run_zero_t2.sh, sha 6714850817fe577121a0d012c12655b4150e41b3ae988a3039a219956eb7d7e4)

- **Pin gate (5 files: engine, driver, verdict, T1 Z1 and C0).** Any mismatch means no scored run (rc 3). The gate caught a real byte change during the build (BUILD-NOTES-T2 deviation 11). The driver refuses to start if runs/t2 already holds JSON results.
- **Stream 1:** Z1R, C0R, N1, GRD, NCUT, N4, then `zero_tables.py --what UNITS --mmax 20000 --shard 0/2`.
- **Stream 2:** the three off-end runs (OFF451, OFF2435, OFF19483; about 4.5 min), then `--shard 1/2`.

  Never more than 2 Python processes, each under memcap 6 (peak memory seen: 0.04 GB).
- **Then:** TABLE, then the verdict (runs/t2/verdict.out).
- **Per-item failures never stop the others.** Every item logs START / END rc. The driver logs progress per unit (progress_shard*.log) and has a STOP-file check between units.
- **Wall time (MEASURED model, BUILD-NOTES-T2 "Timing"):** about 53 min for the units at 2 processes, about 3 min of controls in stream 1 and 4.5 min of off-end runs in stream 2, and 1-2 min for TABLE and the verdict (P_m at every m adds seconds). Total about 60 min.
- **Parse-check:** `run_zero_t2.sh --dry` (runs/t2_dry/) gave pin gate ok; every control command ran to the K-checks with rc 0 and the intended inputs (cut 4, plants {} or {tail_rule_broken}); the three off-end runs ran to the K-checks at (451, 19, 6), (2435, 24, 9), (19483, 30, 12) with K all_pass, guard pass, plants {}; GRD was refused; LAYOUT coverage passed (19720 degrees, 81 units). Re-run after the REFEREE-Z2 changes: pin gate ok (5 files), every item rc 0.

## Inherited, pinned, NOT re-run

- The sealed SYMM controls (A.6, K2, B.2, the D table), as listed in BAR-ZERO-T1.
- The T1 HOLD (91bf8e4867). Its Z1 and C0 files are the replay literals.

## Descriptive only

- Per-unit e_G, e_D, S0max, gAmin and the K7 margin.
- p1 at the top (DEV: 0.807 at m = 19999; the K7 wall is at 0.933, near m = 8.5e4).
- Timings.
- cval_at_measured_eL_INFO.
- The T/c margin profile.
- Sign classes m = 3, 5 mod 8: one-sided, as in [LS] section 6.

## Known potholes carried

- The [LS] section 7 erratum (sigma1 column), from REFEREE-Z1. A4 does not use that column.
- The design's wall numbers are corrected by REFEREE-Z1: the K7 wall is near 8.5e4, the lemma wall near 1e7.
- every-newform README:251, "At some degree the noise should win", is a fixed-height statement. It needs a correction in the next release.

## POST HOC disclosure

Everything in zero/t2/dev/ and zero/t2/replay/ was seen before this draft:
- the DEV envelopes of b08 and b14 (6 of the 81 scored envelopes, all flags true, 784 rows status_ok);
- the top slice at m = 19999;
- the closed-form sweeps (every c_m to 1e4, block edges to 2.5e4);
- the NCUT twin;
- the guard and K-fail plants;
- the hard-end twins;
- the DEV off-end run at b08:odd m = 861 (not a scored off-end unit);
- the real-format smoke test of the verdict on the DEV b08/b14 files;
- the referee's DEV N4 run at the exact scored configuration (b08:0mod4, m = 1020, dd2): planted S0max [0.0010651527611810988...], status_ok True, 40/40 rows (REFEREE-Z2 section 5);
- zero/t2_speed/ (the speedup seat's probes, run with the sealed engine).

The budget, T(m), C_RATE, the KLAW band and M_MAX were all chosen with these in view.

## Blind recomputation that gates RELEASE (doctrine #31; REFEREE-Z2 fix 8)

Not a sealing condition; release of any T2 result waits for it. An independent seat, from [LS] sections 1, 3 and 4 and LEMMA-ZERO-amend1 only (no engine code, no T2 numbers), computes in floating point S0max and e_D for the envelopes of b08:odd (m = 1023, eta0 21, x_c = 7) and b26:odd (m = 19999, eta0 30, x_c = 12). That exercises the new tail path at two cuts. Agreement within 1 percent of the certified balls is required; a disagreement blocks release until explained.

## Seal fields

```
formula_ref: LEMMA-ZERO-amend1.md:1-91, ../../symm/cc/lemma-symm-sealed.md:16-213, ../../symm/cc/cc-spec-symm-sealed.md:18-112, ../../symm/cc/cc-spec-symm-sealed.md:182-192, zero_engine.py:114-117, zero_engine.py:162-187, zero_engine.py:189-243, zero_engine.py:634-695, zero_engine.py:782-816, zero_engine.py:966-974, zero_engine.py:976-1173, zero_tables.py:40-122, zero_tables.py:182-402, verdict_zero_t2.py:18-659
calibrated_on: 91bf8e4867 (BAR-ZERO-T1 HOLD: Z1 and C0 are replayed character for character by the copy) and d3c2583aa5 (SYMM HOLD: the sealed engine, lemma and the B.2 ball of N1)
depends_on: 91bf8e4867, d3c2583aa5
null_not_symmetry: N1 keeps the old height 17 at m = 320 (S0 > 1: the noise term itself, not a relabel); NCUT keeps the old cut x_c = 4 at m = 1020 (the tail zeta(4)^d swamps S0 by 1e11); N4 swaps d_{m+1}(n) for d_2(n) (wrong coefficient bound); GRD puts h/2 beyond R; OFFEND compares the smallest member of a unit with its envelope cell by cell (the direction of A4, not a relabel); the theory-free null (power law through T1 Z1, Z2, no rising height) predicts c_20000 = 0.00181, above T(20000) = 0.00143
target_form: for every m in [281, 20000]: every check of the unit envelope and of the row true, UP(e_L(m)) <= 6, UP(c_m) < LO(2 log2(m)/m) with c_m = log(1 + 2 G0)/(4 G0), G0 = (P_m - 6)/(2 eta0(m)) - 2/(eta0(m)^2 - 1); rate max UP(c_m) m/log2 m <= 1.92; OFFEND: per cell UP(off) <= UP(env) + 1e-30; KLAW (consistency): S0max(unit) in f(K) +/- 0.04; overall HOLD / FAILED / VOID as sealed; all on 256-bit Arb balls
parameters: sigma1(m) = least multiple of 1/4 >= log2(m+1) + 1 (eta0 17.5 .. 30); (x_c, N0) = (4, 20000) for m <= 450, (max(4, ceil(log2(m+1)) - 3), 20000) beyond (x_c 4 .. 12); Bud 6; 27 blocks, 81 units, 19720 degrees; M_MAX 20000
instruments: zero_engine.py 123aeddf090b0c43cb73d7cceef65188f252f89a5b55c1bdcf33046f026b9abf, zero_tables.py d08a34a63090da0c69346234cca7079f772f3dcd6c3a0d31549d47e9cd802971, verdict_zero_t2.py 5263b0632e5e571e8c865da07556355e7473857d1289c0fe71123f64eacb3ba5, run_zero_t2.sh 6714850817fe577121a0d012c12655b4150e41b3ae988a3039a219956eb7d7e4
tolerances: Arb 256 bits; engine radius rule 1e-20 relative; running-sum guard: intersecting balls, midpoints to 1e-60 relative; budget headroom e_L 3.72-3.73 vs 6 (38 percent) at K = 1 (DEV b08, b14); T/c >= 1.0448 (closed form); C_RATE 1.92 vs closed-form max 1.91423; KLAW +/- 0.04 vs DEV deviations -0.003 to -0.018 (smallest margin 0.022); OFFEND 1e-30 vs DEV gap -9.6e-9; NCUT LO(S0) > 1 vs twin 8.4e4; N4 0.02 vs expected ~0.002
ceiling: the termwise method needs sigma1 >= log2(m+1) + 0.53 (DESIGN-ZERO 2.5), so c_m ~ 2 log2(m)/m is the best shape it can give; the run is capped by time (1 h) at 2e4 and the method by K7 near 8.5e4; under GRH every true constant is <= 0, so every c here is far above the true dial
toy_model: Z1R and C0R: the copy at (320, 19) and (280, 17) reproduces the sealed T1 JSONs character for character; N1 reproduces the sealed B.2 ball 1.087457446704978...
```

## Unresolved (for the lead)

1. **KLAW band:** kept at 0.04 (REFEREE-Z2 fix 4); relabelled a consistency check.
2. **Guard criterion:** REFEREE-Z2 section 4 HOLDS (intersection + midpoints to 1e-60; rows use the running ball, which is a rigorous enclosure).
3. **C_RATE:** the referee recomputed every m in [281, 20000]: max rate 1.9142342748 at m = 19483; closed.
4. **Release** is still blocked by the scored run, the blind recomputation above and the prior-art gate.
5. **N4 at m = 1020:** dev-run by the referee (POST HOC above).
