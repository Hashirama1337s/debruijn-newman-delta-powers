# BAR-ZERO-T1 (DRAFT, not sealed): the sealed Sym^m Delta method at a raised measuring height, m = 320 and 453

Build seat, 2026-12-17. Sources: zero/proof/DESIGN-ZERO-v1.md section 5 (the draft bar), zero/referee/REFEREE-Z1.md (required changes 1-7, all applied; map at the end). The lead seals. Nothing here has been run at a scored parameter.

## In plain words

Yesterday's sealed run bounded the heat dial (the de Bruijn-Newman constant) of every symmetric power Sym^m Delta up to m = 280. It stopped near m = 300 because of a noise term (m+1) 2^(-sigma1): at the fixed listening height eta0 = 17 the noise passes 1, and the method has to give up. The design says this wall is an artefact of the fixed height: raise the height by about log2(m) and the noise stays the same size. This test runs the SAME sealed engine, byte for byte unchanged, at four raised heights. Two of them are past the old wall: m = 320 (certified to fail at height 17) and m = 453.

The test can fail in several ways. A scored point fails if any certified check fails anywhere in the 384 tau cells or block S, or if the error budget is exceeded. The must-fail controls fail if the method does NOT break where the theory says it must: at height 17 for m = 320 and 453, and at height 35/2 for m = 453. A planted error with the wrong coefficients must be visible. Two controls must reproduce the sealed run ball for ball.

The bound values c themselves are NOT evidence. They are a closed form of (m, height, budget), and a theory-free extrapolation of the old height-17 staircase lands within 5 percent of three of them. The evidence is in four places: certified HOLDs past the old wall; must-fails at the predicted places; the height-order prediction; and the S0 bands.

## Instrument (reused unchanged)

- Engine: ../../symm/cc/symm_engine.py, executed in place. Its own combined instrument sha must be 07720b67f8e2a47a808ec24e5eb46e8f56371c7e3b75c48f5ec297ae30bbd3fd, and its per-file hashes must equal ../../symm/cc/symm_sha256.txt (listed under "Sealed comparators"). Every result JSON carries both, written by the engine.
- Route B, method U, all 384 cells plus block S. Tail rule of the engine, (x_c, N0) = (4, 20000) for m >= 33. `--xc` and `--N0` are forbidden, so `tail_rule_broken` can never appear. 256-bit Arb.
- Lemma: ../../symm/cc/lemma-symm-sealed.md ([LS]) verbatim. It is stated for any rational eta0 with eta0^2 >= 5. The sealed run used two heights (17 and 12). REFEREE-Z1 Q0 re-read every place where "17" appears and found the lemma HOLDS WITH FIXES at 35/2, 19, 20 and 513/20. The fixes are the F-checks scored here, plus the guard below.
- New files in zero/cc/, hashed with this bar at sealing:
  - run_zero_t1.sh: the driver. It has a pin gate. It refuses to overwrite results. A failure in one item never stops the others.
  - verdict_zero_t1.py: the scorer.
  - parsecheck_t1.py: the parse-check. It runs the unchanged engine file through argparse and stops at the first line of E().
  - n4_plant_t1.py: N4 only. The engine CLI has no plant switch, so this wrapper imports the sealed engine and calls its own E() with the sealed plant flag {"dd2": True}.
- Latent engine hazard (REFEREE-Z1 Q0). JH integrates over [h/2, 30]. If sigma1 > 59.5, the partition gets negative width. The largest sigma1 here is 533/40 = 13.325, so the hazard is not reached. A guard is needed before T2/T3 heights grow (not part of T1).

## Scored items

All comparisons are certified ball comparisons:
- "UP(x) < T" means x.upper() < T.lower().
- "in [lo, hi]" means the whole ball lies inside: LO(x) >= UP(lo) and UP(x) <= LO(hi).
- "A < B" between balls means UP(A) < LO(B).

### Points (HOLD required): every flag true, e_L within budget, cval below T

| id | m | eta0 | sigma1 | K = sigma1 - log2(m+1) | Bud | T (UP(cval) < T) | exact c(P - Bud) (closed form) | budget headroom (float e_L / DEV-twin e_L vs Bud) |
|---|---|---|---|---|---|---|---|---|
| Z1 | 320 | 19 | 10 | 1.6736 | 1 | 0.04695 | 0.0469442116 | 0.726 / 0.749 (twin m=324): >= 25% |
| Z2 | 453 | 20 | 21/2 | 1.6735 | 1 | 0.03571 | 0.0357043529 | 0.716 / 0.732 (twin m=457): >= 26% |
| Z3 | 320 | 35/2 | 37/4 | 0.9236 | 8 | 0.04451 | 0.0445025185 | 6.06 / 6.854 (twin m=324): >= 14% against the hard-side twin |
| Z4 | 320 | 513/20 | 533/40 | 4.9986 | 1/20 | 0.05824 (and so < 0.059, the SCOPE line) | 0.0582373347 | 0.0302 / 0.0307 (twin m=324, run at Bud 1/2): >= 38% |

The exact c values were recomputed twice:
- by the referee in mpmath;
- by this seat from the engine's own closed-form P (P_only + pull, no cells).

Every T sits 2.7e-6 to 7.5e-6 above its exact c. Because cval is a closed form of (m, eta0, Bud), the scored content of a HOLD is that every check passes and e_L <= Bud.

**A Z item PASSES only if all of the following hold** (referee fix 4):
- the file exists;
- completed is True and exceptions == []; otherwise the item is VOID;
- no "stopped" key;
- instrument_sha256 and all six per-file hashes equal the sealed ones;
- plants == {} (no DEV, no tail_rule_broken, no other flag);
- the inputs equal (m, eta0, x_c = 4, N0 = 20000, B, U, Bud, T, cell_subset None, kchecks_only False) exactly;
- K1-K7 are present and K all_pass is True;
- D0 passes;
- the cells list is exactly k = 0..383 and block S is present;
- G1_all_cells, D1_all_cells, blockS_G1, blockS_D1, R0, L1, L2, L3 and radius_rule_pass are True, and n_cells = 384;
- the verdict's own radius rule passes on P, e_G, e_D, e_R, e_L, S0max and cval;
- UP(e_L) <= Bud;
- the verdict recomputes cval from P, Bud and eta0 with the closed form, and that ball meets the engine's cval ball;
- both balls are certainly below T.

Any required key that is absent means FAIL.

### Controls (C0 and N1 run first)

- **C0, exact regression (referee fix 2).** m = 280, eta0 = 17, Bud = 20, T = 0.04984. All the Z conditions apply, and in addition the following must hold:
  - the result strings for e_G, e_D, S0max, e_R and e_L, and the constant P, are identical, character for character, to the sealed envelope run ENV_m280.json. The [FL] envelope for class 0 mod 4 of [251, 280] ran at m = 280 itself, so this is the same computation;
  - the cval ball meets the sealed table value cval_280 (D_perdegree.json).
- **N1, certified must-fail, exact regression of sealed B.2 (fix 1).** m = 320, eta0 = 17, no Bud. All of the following must hold:
  - completed with no exception; K all_pass;
  - the cell-383 S0 ball is identical to the B2_m320.json ball;
  - LO(S0) > 1 there;
  - D1_fail_cells is exactly 339..383;
  - block S has D1 True;
  - D1_all_cells is False;
  - the results carry no e_L, cval or L1 (the engine refuses by omission).
- **N2, certified must-fail (fix 1).** m = 453, eta0 = 35/2 (K = 0.4235), no Bud. The run completes without exception, K all_pass holds, LO(S0) > 1 at cells 0 and 383, D1_all_cells is False, and there is no e_L, cval or L1.
  - DEV twin at m = 457: S0 = 1.164 at cell 0 and 1.660 at cell 383. Float at m = 453: 1.15 at tau = 1/128.
  - Together with Z3 (m = 320 HOLDs at the same height), N2 brackets the break in m at a fixed height.
- **N3, certified must-fail (fix 1).** m = 453, eta0 = 17. Same conditions, with LO(S0) > 1 at cell 383 (DEV twin m = 457: 4.626).
- **N4, planted error, a negative control that can fail.** Run the Z1 point with the sealed plant flag dd2: the coefficients are d_2(n) instead of d_321(n) (spec B.5), and the JSON must carry plants == {"dd2": True}.
  - The planted run must complete with K all_pass, and UP(S0max) < 0.02.
  - In the SAME run, the honest Z1 must have LO(S0max) >= 0.02. This contrast is what lets the control fail: an instrument blind to the coefficient degree gives N4 FAIL.
  - If Z1's S0max is unavailable, N4 is VOID, because the control then has no content.
  - DEV twin (m = 324, dd2): 0.00214, which is 9x headroom.
- **F, side checks of [CC] F at the new heights.** For each Z run, computed from the run's own p1 and exact sigma1 and h:
  - F.2: 2h(1 - UP(p1)/4) >= 1/h;
  - F.4: eta0^2 >= 5;
  - F.5: eta0 >= h;
  - sigma1 = (1 + eta0)/2 and h = sigma1 + 1/2 exactly.

  The engine does not check F.2 or F.5 (symm_controls.py:194-198 covers only heights 17 and 12), so the verdict does. REFEREE-Z1 values: F.2 margin 18.35, 19.17, 16.98, 24.43; eta0 - h = 8.5, 9.0, 7.75, 11.825.

The driver demonstrates "a crash is VOID": the verdict selftest has a Z3 exception plant that scores VOID. A must-fail that crashes is VOID, never "failed as expected" (spec L.4).

### Predictions (these test the theory)

- **S1 (S0 bands).** The whole S0max ball lies in the band:

  | item | band | float | DEV twin |
  |---|---|---|---|
  | Z1 | [0.40, 0.45] | 0.4228 | 0.4293 |
  | Z2 | [0.40, 0.45] | 0.4206 | 0.4252 |
  | Z3 | [0.80, 0.88] | 0.8408 | 0.8558 |
  | Z4 | [0.030, 0.040] | 0.0344 | 0.0348 |

- **H (height order at m = 320, referee fix 3).** For X in {S0max, e_D}: X(Z4, 513/20) < X(Z1, 19) < X(Z3, 35/2), certified (UP < LO at each step). Float S0: 0.034 < 0.423 < 0.841. Float e_D: 0.029 < 0.724 < 6.06. This is labelled a PREDICTION, not a consequence of the lemma: the [LS] section 7 claim "nonincreasing in sigma1" is partly false (erratum below). That the method improves with height is exactly what is being tested here.
- **S4 (worst cell).** In each Z run, the S0 ball of cell 383 (tau = 1/2) is certainly above the S0 ball of every other cell and of block S, and S0max is the cell-383 ball.
- **NULL (theory-free null, sealed-test rule 15).** PASS if Z2 HOLDs and at least one of Z1, Z3, Z4 HOLDs. That refutes the null "the ceiling near m = 301-304 is intrinsic". This null is the published sentence "At some degree the noise should win", and it predicts FAIL at every height for m >= 305. The c-value comparison below is printed but carries no weight.

### Consistency check (not evidence, referee fix 5)

- **S2.** S0max(Z2)/S0max(Z1) in [0.97, 1.02]. Float 0.9948; DEV twins 0.9905.
- This is relabelled a CONSISTENCY check (doctrine #23). It is NOT a test of the "K-law". The leading 2-part term d_d(2) 2^(-sigma1) = 2^(-K) is identical by construction once K is matched, so the agreement is close to arithmetic.
- Why not a far-m K-matched point scored at +/-1% against the closed-form 2-part sum? The sealed engine's fixed tail rule (4, 20000) is safe only to about m = 450-600 and dead by m = 1000 (design 1.3). So the sealed instrument cannot reach a point far enough in m to add content beyond Z1/Z2 (133 apart). A far point needs the T2 engine copy with the moving cut, which is out of T1 (no engine change here). The far-m K test is deferred to T2.

## Theory-free null, with numbers

The seen sequence is the certified height-17 staircase, (200, 0.06554583), (250, 0.05422737), (280, 0.04983003). Extrapolations with no theory:

| null | m = 320 | m = 453 |
|---|---|---|
| quadratic in 1/m through the three points | 0.04554 | 0.03765 |
| power law through the last two (exponent 0.746) | 0.04510 | 0.03480 |

| point | exact c | distance from quad / pow | counts as evidence? |
|---|---|---|---|
| Z1 | 0.04694 | 3.1% / 4.1% | no (within the 5% band) |
| Z2 | 0.03570 | 5.2% / 2.6% | no (within the 5% band of one null; the two nulls themselves span 0.0348-0.0377) |
| Z3 | 0.04450 | 2.3% / 1.3% | no (within the 5% band) |
| Z4 | 0.05824 | 28% / 29% | no. It differs, but only because the closed form rises with eta0 (c ~ eta0/m); the null ignores height. This is arithmetic, not a test of the theory |

**So the c values are not evidence for the rising-height theory wherever they sit inside the null's band (Z1, Z2, Z3). Z4's distance is a height effect of the formula.** They are theorem values, nothing more.

What does discriminate:
1. HOLD at all at m = 320 and 453 (NULL item). The fixed-height trend S0 = 0.567, 0.762, 0.894, 1.087 at m = 200, 250, 280, 320 puts S0 far above 1 at m = 453 under any rule that does not shift the height with log2 m.
2. The certified must-fails N1, N2, N3 at the places the K-picture puts them.
3. The pair Z3 / N2 at one height.
4. The height-order prediction H and the S1 bands.

The verdict prints the c-distance line, using a 5% band, for the record.

## Verdict semantics (referee fix 4)

- Per item, the result is PASS, FAIL or VOID.
  - A result file that is absent or unreadable, or any required key that is absent, is FAIL.
  - A crash (completed not True, or a non-empty exceptions list) is VOID for that item.
  - Any plant on a scored or control run is FAIL. N4 is the exception: it must carry exactly {"dd2": True}.
- **Overall HOLD** only if every item (C0, N1, Z1-Z4, N2, N3, N4, F, S1, S2, H, S4, NULL) is PASS. Otherwise the overall result is **FAILED**, with the FAIL and VOID items named. If no item FAILed and some are VOID, the verdict says so, and the lead may settle VOID.
- Group lines are printed for information:
  - CONTROLS (C0, N1-N4, F);
  - POINTS (Z1-Z4);
  - PREDICTIONS (S1, H, S4, NULL);
  - CONSISTENCY (S2).

  A CONTROLS failure means the instrument is not trusted at the new heights.
- The verdict reads only the result JSONs in runs/t1/. Every comparator is a literal in verdict_zero_t1.py and is printed in full below. Nothing is read from symm/ at scoring time; the symm/ files are pinned by the driver's gate instead.
- Selftest (`verdict_zero_t1.py --selftest`, run under memcap 4, output in selftest_verdict.out). It scores a clean synthetic set as HOLD, and each of these plants as expected:

  | plant | scored |
  |---|---|
  | missing key: Z1 L1 deleted | Z1 FAIL |
  | wrong S0: N1 cell-383 ball changed in the 40th digit | N1 FAIL |
  | wrong S0: Z1 S0max = 0.47 | S1 FAIL |
  | plant not empty: Z2 plants {dd2: True} | Z2 FAIL |
  | crash: Z3 exception | Z3 VOID |
  | missing file: N3 | N3 FAIL |
  | blind instrument: N4 S0max = honest value | N4 FAIL |
  | must-fail carrying a cval: N2 | N2 FAIL |
  | forbidden --xc: Z1 x_c = 5 | Z1 FAIL |

  Result: SELFTEST PASS.

## Sealed comparators (literals of verdict_zero_t1.py, printed in full)

- Instrument:
  - combined sha 07720b67f8e2a47a808ec24e5eb46e8f56371c7e3b75c48f5ec297ae30bbd3fd;
  - symm_engine.py bd20672c42199d6b86ad2e5c5b812e938b15b723ff72a33353a837ef2706c737;
  - symm_theta.py 120c5ea49b1a630e22f5c9d1bb24a5f1aad081f3eabcbff3a8d9ef3e602918b3;
  - symm_controls.py 3c8f600719a52ed54a9447fa3a575135e7cfcbb5c97af15ae7889148a1bbac73;
  - symm_tables.py 07cfad14f8be4eabe42c409117d6bc1e468c517818297b82436f6f56647ed4b9;
  - verdict_symm.py 3e2434578acb549ff9dc160d04ab9786cce71af39657d5e9dc46c485cdfdf6c3;
  - run_symm.sh 5d88e7c39be3c2ac38bac421e11d3e3bcac12b93079c9925bcdaf8717a2b1d73.
- Fixed run parameters: x_c = 4, N0 = 20000, 384 cells.
- Z1 (320, "19", Bud "1", T "0.04695"); Z2 (453, "20", "1", "0.03571"); Z3 (320, "35/2", "8", "0.04451"); Z4 (320, "513/20", "1/20", "0.05824").
- C0 (280, "17", Bud "20", T "0.04984"). C0 exact strings:
  - e_G = [0.002731133913270770058669142688286596861595 +/- 1.89e-43]
  - e_D = [9.838852984035242223143522217911796966789 +/- 2.10e-40]
  - S0max = [0.8940003103676964852477264856412080144587 +/- 2.74e-41]
  - e_R = [2.213544204477120422413837375030546921723e-1284 +/- 2.85e-1324]
  - e_L = [9.841584117948512993202191360600083563650 +/- 3.86e-40]
  - P = [637.6471697216966062391616928165165000620 +/- 2.63e-38]
  - the cval ball must meet [0.04983003059556183868381159071698425644745 +/- 2.80e-42]
- N1 (320, "17"):
  - cell-383 S0 = [1.087457446704978383855002591913195952282 +/- 1.40e-40];
  - D1_fail_cells = 339, 340, ..., 383 (45 cells);
  - blockS_D1 True.
- N2 (453, "35/2"): LO(S0) > 1 at cells 0 and 383. N3 (453, "17"): LO(S0) > 1 at cell 383.
- N4 (320, "19", Bud "1", plants {"dd2": True}): UP(S0max) < 0.02 <= LO(S0max of Z1).
- S1 bands: Z1 [0.40, 0.45], Z2 [0.40, 0.45], Z3 [0.80, 0.88], Z4 [0.030, 0.040].
- S2 band: [0.97, 1.02]. S4 worst cell: 383.
- NULL nulls: quad 0.04554 (m = 320), 0.03765 (m = 453); pow 0.04510, 0.03480; band 0.05.

## Run (run_zero_t1.sh)

- **Order:** C0, N1, Z1, Z2, Z3, Z4, N2, N3, N4. One process at a time, each under `py -3.11 <MEMCAP> 4 py -3.11`.
- **Engine calls** (`ENG = ../../symm/cc/symm_engine.py`, output runs/t1/<ID>.json, label ZERO_T1_<ID>):

  | item | arguments |
  |---|---|
  | C0 | `--m 280 --eta0 17 --bud 20 --T 0.04984` |
  | N1 | `--m 320 --eta0 17` |
  | Z1 | `--m 320 --eta0 19 --bud 1 --T 0.04695` |
  | Z2 | `--m 453 --eta0 20 --bud 1 --T 0.03571` |
  | Z3 | `--m 320 --eta0 35/2 --bud 8 --T 0.04451` |
  | Z4 | `--m 320 --eta0 513/20 --bud 1/20 --T 0.05824` |
  | N2 | `--m 453 --eta0 35/2` |
  | N3 | `--m 453 --eta0 17` |
  | N4 | `n4_plant_t1.py --label ZERO_T1_N4 --out runs/t1/N4.json` (the engine's E(320, 19, 4, 20000, B, U, plants {"dd2": True}, Bud "1")) |

- **Logging and gates:**
  - Every item logs START and END rc=... to runs/t1/run.log. A nonzero rc or a crash never stops the next item (sealed-test rule 9).
  - The pin gate runs first. It checks the 6 instrument files and the 6 inherited files (below); any mismatch means no scored run (rc 3). A failure test on a scratch copy with one hash altered printed "PIN GATE FAILED: no scored run" with rc 3 (runs/t1_parsecheck/pingate_failure_test.log).
  - The driver refuses to start if runs/t1/ already holds a JSON.
- **Early control look.** After N1, the driver writes a look at the C0 and N1 verdict lines into the log, for information only. The design said "if C0 or N1 misbehaves, stop"; this driver does not stop, by rule 9, so the lead decides.
- **Verdict:** at the end, runs/t1/verdict.out.
- **Wall time:** 9 runs of 24-45 s each (DEV timing), about 5-7 minutes in total, peak memory 0.04 GB. This is under 10 minutes, so no tricks pass is required.
- **Parse-check (rule 10), done 2026-12-17 07:19.** `bash -n` ok. `run_zero_t1.sh --dry` executed every one of the 9 distinct commands up to the first line of E(), through argparse, the tail rule and the fmpq parse of eta0, with no arithmetic and no output file. All gave rc 0, and E() received exactly the intended (m, eta0, x_c, N0, route, method, plants, Bud, T). Logs: runs/t1_parsecheck/parsecheck_clean.log, and a rerun in parsecheck_clean_rerun.log.
- **Planted driver error (rule 9):** `--dry --plant-driver-error Z2`. Z2 ended with rc 2 (argparse: invalid int), and the other 8 items still ran START/END with rc 0 (parsecheck_plant_Z2.log).

## Blind seat (before anything is claimed; not an item of this verdict; referee fix 3)

- An independent seat recomputes, in floats with 1% bands, the following:
  - S0max and e_D at Z1, Z3 and Z4;
  - S0 at cells 0 and 383 for N2.

  Z4 and N2 are included because the only new code path is a non-integer, non-dyadic sigma1 (37/4, 533/40, and 37/4 at m = 453).
- The seat gets only the spec text:
  - [LS] sections 1, 3 and 4 (lemma-symm-sealed.md:16-60 and 90-128);
  - [CC] section 3, the cell grid and normalisation (cc-spec-symm-sealed.md:68-72);
  - [CC] sections 4.1-4.2 (cc-spec-symm-sealed.md:74-85).
- It never sees zl.py, the design tables, the DEV outputs, this BAR or the run JSONs.
- No hidden-target file is needed: the seat gets the spec, not the bar.

## Inherited controls (referee fix 7; pinned, NOT re-run)

The height-free controls of the sealed SYMM run (seal d3c2583aa5) are inherited, not repeated:
- K2: sup X^2 |psi''(X)| <= 2.41. Height- and m-free; it is re-evaluated anyway inside every engine call as part of the K-checks.
- A.6: psi' positivity at abscissa 3/4. Height-free.
- B.2 and the D table: used here as regression literals.

Pinned files (sha256), checked by the driver's pin gate before any run:
- symm/cc/runs/main/final.log cb7aa6c54a362ba3e0816ec85956710f66d42fe7605a9d7d05ee99b4093f69f4 ([FL]: "A.6 PASS min LO Re psi'(3/4+it)=[6.54461991847e-5 ...]"; "B.2 PASS m=320 K=True cell 383 S0=[1.08746 +/- 2.56e-6]"; "D m=280 PASS UP(cval)=[0.04983003060 +/- 4.44e-12] < 0.04984"; TABLE 1/2/3 HOLD)
- symm/cc/runs/main/verdict_symm.json 0594bf986c7b5471f04da1882dba3f268ef4a3ef7febefeecbb6abd0f54e4b1a
- symm/cc/runs/main/A6.json accdac0918e3aaef7b373c161f743b79601f5ad23fc385c661309dae89a81f2c
- symm/cc/runs/main/B2_m320.json 7b2365a54e07636323b05b45c56c31a7d1eb5719650f75f81bc0cac0a1d77874 (source of the N1 literals)
- symm/cc/runs/main/ENV_m280.json e7ec9f4a2028f09ee3131e71d6424bf88cf3e1a25de06421f804f3a48b4c2a9c (source of the C0 literals)
- symm/cc/runs/main/D_perdegree.json 9a5938acd15668570177382739a2129c8b2ed48b22861d36fd45363574f3380d (source of cval_280)

We do not claim that any of these was re-run.

## Descriptive only (reported, never scored)

- cval_at_measured_eL_INFO.
- e_G, gAmin, S0 at cell 0 and block S.
- The K-check sides and margins (K7 in particular).
- The per-cell D1 pattern of N2 and N3 beyond the scored cells.
- Run times and versions (python-flint, mpmath, python).
- The c-distance-to-null line.
- The sign class of m = 453 (453 = 5 mod 8, root number -1). The upper bound does not depend on the sign ([LS] section 6, "Every constant ... the same for both signs"). Only the two-sided squeeze (Lambda >= 0) is unavailable for this class.

## Known potholes carried (not scored, not fixed here)

- **[LS] section 7 erratum (REFEREE-Z1).** The "in sigma1" column claims omega_c and K_S are nonincreasing in sigma1. At m = 324, K_S = omc = 0.3817, 0.4263, 0.5751 and 1.5114 at heights 17, 35/2, 19 and 513/20: they increase. No sealed step and no T1 step uses this column. It is the reason H is a prediction.
- **Design wall numbers (REFEREE-Z1).** The first wall of the sealed method is engine check K7, near m = 8.5e4 (p1 about 0.933). Next is the lemma itself (p1 = 4/3) near m = 1e7, not 1e10. T1 is far from both (p1 about 0.49-0.50 here).
- **The every-newform README:251 sentence "At some degree the noise should win" is a fixed-height statement.** If Z1 holds, correct it plainly in the next release (not edited here).

## POST HOC disclosure (referee fix 6): everything seen before this bar

All of the following existed and were seen by the design seat, the referee, this build seat or the lead before sealing. Budgets, heights, thresholds and bands were all chosen with them in view. T1 tests whether certified arithmetic at the exact scored points confirms them; it is not a blind prediction.

1. **FLOAT (design seat, zero/proof/scratch/).**
   - Scripts: zl.py 3508d254..., pre1.py babf3fbf..., pre2.py 331ec92c..., pre3.py 31fdc20b..., t3scan.py c4cd3941..., thr.py e8455fe3..., showj.py 8fa55ec7..., fixdoc.py fdadcc35....
   - Outputs: pre2_320.out 471d3a5f..., pre2_big.out 27642464..., pre3.out 46a4d793..., t3scan.out e63c5567..., thr.out 09691e6f....
   - zl.py descends from symm/proof/scratch/design.py; it is not independent of the engine.
2. **DEV (sealed engine unchanged, certified balls, unscored; zero/proof/scratch/dev/).**
   - dev_m324_eta19.json ef229be0...: the Z1 twin. It is NOT in devtwins.sh or devtwins.out (it was run separately; disclosed here).
   - dev_m457_eta20.json 62b95002...: the Z2 twin.
   - dev_m324_eta35_2.json 970c92bd...: the Z3 twin.
   - dev_m324_eta513_20.json 6967d477...: the Z4 twin. **It was run at Bud 1/2, not the scored 1/20.** Its e_L = 0.0307 is still below 1/20.
   - dev_m457_eta35_2.json c14e6170...: the N2 twin.
   - dev_m324_eta17.json c365e9ad...: the N1 twin.
   - dev_m457_eta17.json 5a8757da...: the N3 twin.
   - **dev_m319_eta19_cells.json f93d004c...: m = 319, eta0 = 19, cells 0 and 383 only (S0 0.3751 and 0.4206). This run is not listed in DESIGN-ZERO-v1.** It is a near neighbour of Z1 (m = 319 vs 320, same height); its cell-383 S0 is essentially the Z1 value.
   - devtwins.sh 07387351... and devtwins.out 59b27011....
3. **DEV (this build seat, zero/cc/dev/).**
   - dev_n4_twin.py and DEV_N4twin_m324_eta19_dd2.json: the N4 twin at m = 324, eta0 = 19, plant dd2. S0max = 0.002142, e_D = 0.001749, all flags true, 23.7 s, sha 07720b67.
   - DEV_N4twin.log.
4. **Closed-form evaluations (this build seat, <SCRATCH> zt1/thr.py).** P and cval at C0 and Z1-Z4 from the engine's own P_only and pull (no cells, no Dirichlet or Gamma error terms). These are the exact-c column above, plus F.2 margins of 18.346, 19.169, 16.976 and 24.432.
5. **Referee scratch (REFEREE-Z1, <SCRATCH> refz1/).** thr.py and summ.py: mpmath recomputation of P, the exact c values and the nulls.
6. **POST HOC dry check of the verdict** (zero/cc/posthoc/POSTHOC-dry-dev-twins.out). The scorer was run on the DEV twin JSONs mapped onto item names: Z1←324/19, Z2←457/20, Z3←324/35/2, Z4←324/513/20, N1←324/17, N2←457/35/2, N3←457/17. It is labelled POST HOC on every line and is not a verdict. It showed the code paths working:
   - F, S1, S2, H and S4 PASS on the twins;
   - the must-fail content of N2 and N3 held, failing only on "inputs differ";
   - the Z items failed only on "inputs differ" and "L3 absent" (the twins had no T);
   - C0 and N4 had no twin and FAILED as missing files.
7. **The thresholds and bands** are those of DESIGN-ZERO-v1 section 5, unchanged.

## Seal fields

```
formula_ref: ../../symm/cc/lemma-symm-sealed.md:16-187, ../../symm/cc/cc-spec-symm-sealed.md:18-112, ../../symm/cc/cc-spec-symm-sealed.md:225, ../../symm/cc/cc-spec-symm-sealed.md:311-320, ../../symm/cc/symm_engine.py:76-97, ../../symm/cc/symm_engine.py:156-215, ../../symm/cc/symm_engine.py:218-264, ../../symm/cc/symm_engine.py:605-664, ../../symm/cc/symm_engine.py:671-718, ../../symm/cc/symm_engine.py:742-858, ../../symm/cc/symm_engine.py:860-935, ../../symm/cc/symm_engine.py:937-944, ../../symm/cc/symm_engine.py:947-1113, verdict_zero_t1.py:18-67, verdict_zero_t1.py:109-116
calibrated_on: d3c2583aa5 - the sealed SYMM run (HOLD): its instrument (combined sha 07720b67...) is reused unchanged, and its ENV_m280 / B2_m320 / D_perdegree balls are the C0 and N1 regression literals
depends_on: d3c2583aa5
null_not_symmetry: N1, N3 (height 17 at m = 320, 453) and N2 (height 35/2 at m = 453) put sigma1 - log2(m+1) below the break, which changes the size of the Dirichlet sum S0 itself (not a sign, relabel or gauge); N4 replaces the coefficients d_321(n) by d_2(n) (wrong degree of the L-function's coefficient bound); the theory-free null (height-17 staircase extrapolated, and "the ceiling near 301-304 is intrinsic") changes the predicted outcome at m = 320 and 453 from HOLD to FAIL at every height
target_form: per Z item: every engine check true, UP(e_L) <= Bud, and UP(cval) < T with cval = log(1 + 2 G0)/(4 G0), G0 = (P - Bud)/(2 eta0) - 2/(eta0^2 - 1) (thresholds T = 0.04695, 0.03571, 0.04451, 0.05824, each rounded up from the exact closed form by 2.7e-6 to 7.5e-6); must-fails: LO(S0) > 1 at the named cells; C0/N1: character-identical balls; bands: whole ball inside [lo, hi]; all on 256-bit Arb balls
parameters: m = 320, 453 (scored), 280 (C0); eta0 = 17, 35/2, 19, 20, 513/20; Bud = 1, 8, 1/20 (scored), 20 (C0); K = sigma1 - log2(m+1) = 0.17 (N3), 0.42 (N2), 0.67 (N1), 0.87 (C0), 0.92 (Z3), 1.67 (Z1, Z2), 5.00 (Z4)
instruments: run_zero_t1.sh, verdict_zero_t1.py, parsecheck_t1.py, n4_plant_t1.py, ../../symm/cc/symm_engine.py (sealed, unchanged; combined instrument sha 07720b67f8e2a47a808ec24e5eb46e8f56371c7e3b75c48f5ec297ae30bbd3fd)
tolerances: Arb 256 bits, engine radius rule 1e-20 relative (unchanged); T above exact c by 2.7e-6..7.5e-6 (the T are ceilings on a closed form; the real margin is the budget): e_L/Bud float vs hard-side DEV twin: Z1 0.726/0.749 of 1 (>= 25% headroom), Z2 0.716/0.732 of 1 (>= 26%), Z3 6.06/6.854 of 8 (>= 14%), Z4 0.030/0.031 of 1/20 (>= 38%); N2 LO(S0) > 1 vs twin 1.164 (cell 0) and 1.660 (cell 383); N3 vs twin 4.63; N4 UP(S0max) < 0.02 vs twin 0.0021 (9x); S1 bands contain float and twin with >= 0.02 room (Z3 upper edge 0.88 vs twin 0.856)
ceiling: within this termwise method sigma1 >= log2(m+1) + 0.53 is forced (design 2.5, REFEREE-Z1 CORRECT), so the best c at m = 320 is about 0.0444 (Z3: 0.04450 at Bud 8, K = 0.92, already near the break K = 0.75); the true constants are <= 0 under GRH, so every c here is far above the true dial
toy_model: C0 = (m = 280, eta0 = 17) through the same engine must reproduce the sealed ENV_m280 balls character for character and the sealed cval_280 = 0.04983003059556...; N1 must reproduce the sealed B.2 cell-383 ball 1.087457446704978... exactly
```

## Referee fix map (REFEREE-Z1 required changes 1-7)

1. **N1-N3 certified must-fails.**
   - N1 requires the exact B2_m320 ball, LO(S0) > 1, the D1 fail list 339..383 and block S true.
   - N2 requires LO(S0) > 1 at cells 0 and 383. N3 requires LO(S0) > 1 at cell 383.
   - A crash is VOID.
2. **C0 exact regression.** Character-identical to ENV_m280 for e_G, e_D, S0max, e_R, e_L and P, and the cval ball meets the sealed cval_280. The "single-degree, may be smaller" wording is removed.
3. **New code path.** Z4 and N2 are added to the blind seat, which gets [LS] sections 1, 3, 4 and [CC] section 3 plus 4.1-4.2. The height-order item H is scored and labelled a prediction.
4. **Verdict semantics.** Applied in full: completed, no exceptions, plants == {}, no --xc/--N0, 384 cells plus block S, K all_pass, D0, G1/D1 in all cells, R0, L1, L2, L3, the radius rule, the sha. A missing key is FAIL and a crash is VOID.
5. **S2 relabelled as a consistency check.** The far-m alternative is impossible on the sealed engine (tail rule); it is deferred to T2.
6. **Disclosure.** All DEV JSONs are listed, including dev_m319_eta19_cells.json and the (324, 19) twin absent from devtwins.*, as are all float files. The Z4 twin's Bud 1/2 is stated.
7. **Inherited A/B controls.** Pinned by hash in the driver's gate. We do not claim they were re-run.
