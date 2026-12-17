# BAR-SYMM (DRAFT, not sealed): certified de Bruijn-Newman bounds for L(s, Sym^m Delta), degree m + 1, level 1

DRAFT written by the build seat 2026-12-17 from proof/CC-SPEC-SYMM-v3.md (the spec, authoritative). The lead seals; nothing here is sealed.

## In plain words

Ramanujan's Delta function has a whole tower of relatives, its symmetric powers, one for every m = 1, 2, 3, ...; the m-th one is an
L-function of degree m + 1. For each of them we want a certified number c_m < 1/2 that bounds its de Bruijn-Newman constant, the
"how far from the Riemann hypothesis can the zeros be pushed" dial. The proof (LEMMA-L-SYMM-v3) turns the bound into a finite list of
checks with explicit constants: a Gamma part e_G, a Dirichlet part e_D and a remainder e_R, each a supremum over a heat parameter tau in
(0, 1/2]. This run computes all of them in interval arithmetic for m = 1..16 (table 1, height 17), for every m in 17..280 by envelopes
(table 2), and for m = 3..16 at height 12 (table 3, chosen after looking: POST HOC). It also runs controls that must pass (the known
Delta value 0.49200767 reproduced two ways, a theta-function symmetry test that sees a wrong Gamma factor, two integration methods
compared) and planted errors that must fail. The run can fail: every table threshold sits only 1e-6 to 1e-5 above the float value, a
planted error that does not fail voids everything, and the published recentring must break at m = 9, 10 and the new route near m = 300.

## Predictions (copied from spec section K; the verdict script verdict_symm.py holds every threshold as a literal)

Positive controls (P; a FAIL in any except A.2b voids everything):
- A.0: m = 1..8 at truncation 1600 (underflow rule), y in {1.1, 1.3, 1.7}: abs(R - eps_m) <= 5e-3; nulls N1-N4 (N4: M = {6, 7, 33/2, 35/2}): max_y abs(R - 1) > 0.05 and max_y abs(R + 1) > 0.05.
- A.1: sealed instrument passes; UP(c(12, 1)) in [0.49200766, 0.49200767].
- A.2a: P in [0.80139265, 0.80139266]; UP(e_L) <= 0.01; UP(cval) in [0.49200766, 0.49200767].
- A.2b (separate prediction): UP(e_G) <= 0.0034368; UP(e_D) <= 0.0032346; UP(e_R) <= 1e-20.
- A.3: route A, m = 1: G1, D0, D1, L1 (0.01), L2 pass; UP(cval) in [0.49200766, 0.49200767].
- A.4: m = 1..16: UP(abs(P - Pref_m)) <= 1e-16 (16 values printed in spec A.4).
- A.5: (a) m = 16, every cell: LO(EG^Q) <= UP(EG^U) <= 1.10 UP(EG^Q); LO(ED^Q) <= UP(ED^U) <= 1.02 UP(ED^Q). (b) m = 14, 15, 16 on (2, 200) and m = 33 on (4, 20000), cells 0, 192, 383: 16 near rows LO(Q) <= UP(U) <= 1.10 UP(Q); 8 far rows LO(Q) <= UP(U) <= 250 UP(Q).
- A.6: 3840 cells on [0, 60]: LO(Re psi'(3/4 + it)) > 0; 1/36 > 0; null at abscissa 1/4 fails.

Negative controls, planted errors, must-fail items (B; each must behave as stated, else INSTRUMENT FAIL; a must-fail that crashes is VOID):
- B.1: route A: m = 10: UP(Glow - e0) < 0 in cell 383; m = 9: in cell 383 either UP(Glow - e0) < 0, or LO(Glow - e0) > 0 and LO(S0) > 1; m = 7 with Bud 0.75: G1, D1, L1, L2 pass.
- B.2: m = 320: K-checks pass; LO(S0) > 1 in cell 383 (m = 300..306 descriptive, not scored).
- B.3: (a) K1 fails; (b) K1 bypassed, Bud 0: G0 in [-0.0592, -0.0590].
- B.4: m = 2, nu forced 0: P outside [1.31334081, 1.31334082].
- B.5: d_2 planted at m = 12 (method U): UP(e_D) < 0.0175; correct table-1 run: LO(e_D) >= 0.0175.
- B.6: correct run at m = 12: theta_12 in [10.21017612, 10.21017613] and LO(Th) >= 10.21 in cell 383; with theta_m forced 0: UP(Th) < 10.21.
- B.7: E(64, 17, 2, 200, B, U): LO(S0) > 0.5 in cell 383; E(64, 17, 4, 20000, B, U): UP(S0max) < 0.2.

Tables:
- C rows m = 1..16: K1-K7, G1, D0, D1, R0 (1e-9), L1 (Bud), L2, L3 (T) and the P window (P_m +- 1e-8), with (Bud, T) = (0.01, 0.49201), (0.01, 0.48494), (0.01, 0.47352), (0.02, 0.46553), (0.02, 0.45271), (0.02, 0.44332), (0.02, 0.43135), (0.03, 0.42267), (0.03, 0.41067), (0.03, 0.40169), (0.03, 0.39095), (0.04, 0.38296), (0.04, 0.37255), (0.04, 0.36460), (0.04, 0.35537), (0.04, 0.34831).
- C.max: maximum at m = 1, below 0.49201; strictly decreasing in m.
- D.0: coverage of 17..280 by the 21 (block, class) pairs.
- D blocks: per block and class: K-checks, G1, D0, D1 at m_K; per degree: K1, R0, L1 with Bud = 0.10, 0.20, 0.40, 1.0, 1.8, 6.0, 20 for blocks ending at 32, 64, 100, 160, 200, 250, 280; L2.
- D named degrees: UP(cval_m) < T for (m, T) = (17, 0.33978), (32, 0.25265), (33, 0.24812), (64, 0.16222), (65, 0.16044), (100, 0.11607), (101, 0.11533), (160, 0.07920), (161, 0.07889), (200, 0.06555), (201, 0.06571), (250, 0.05423), (251, 0.05504), (280, 0.04984).
- D staircase: max UP(cval_m) over [17, 280] < 0.33978; [32, 280] < 0.25265; [64, 280] < 0.16222; [100, 280] < 0.11607; [160, 280] < 0.07920; [201, 280] < 0.06571.
- D.1, D.2, D.3, D.4: as stated in spec section D.
- E rows m = 3..16 (scored separately; height 12 POST HOC): as C with eta0 = 12, P window +- 1e-7, and (Bud, T) = (0.06, 0.47141), (0.08, 0.46228), (0.10, 0.44447), (0.12, 0.43325), (0.14, 0.41750), (0.17, 0.40765), (0.18, 0.39195), (0.21, 0.38172), (0.23, 0.36846), (0.27, 0.35981), (0.29, 0.34709), (0.33, 0.33849), (0.36, 0.32775), (0.41, 0.32050).
- F.1-F.5: exact checks as stated.

Verdict lines: HOLD for table 1 (with C.max), table 2 (with D.0-D.4 and the staircase) and table 3, given separately, each requiring all of A (except A.2b) and all of B to behave as stated, and A.0 finished and passed.
Descriptive only (not scored): route A at m = 8; route B at m = 300..306; the stretch block [281, 300]; cval at the measured e_L; every canary.
What counts as FAILED: spec section G, unchanged. No budget, threshold, block, tail parameter, grid, node set or method assignment may be changed after seeing results.

## POST HOC disclosure (spec section H, copied)

All of the following float material existed, and was seen by the design seat or the lead, before the spec was written. Budgets, thresholds, blocks, the tail parameters, the height 12 of table 3 and the method assignment were all chosen with these floats in view. The sealed run tests whether certified arithmetic confirms them; it is not a blind prediction of the float values.
1. proof/scratch/ (design seat): design.py, design_v1.py, big.py, brk.py, tier2.py, final.py, final2.py, final3.py, chk.py, truth.py, env.py, arbtime.py, uprobe.py, uprobe2.py, thetaprobe.py, blockS.py, tailchk.py, a5probe.py, patch.py, patch2.py, mk_*.py, fix*.py and their outputs table17.out, optB.out, brk.out, final.out, final2.out, final3.out, truth.out, thetaprobe.out.
2. seats/compute/ (computing seat): REPORT.md, table.md (Arb values of P_m for m <= 16, quoted in A.4), logs and JSON.
3. referee/scratchA/ and referee/scratchB/: independent float recomputations of thresholds, break degrees, Re psi'.
4. gate/src/symm_sign.py, symm_sign2.py, rootnumber_check_*.out: the float theta-symmetry values quoted in A.0.
5. The eta0 = 12 table (E) is POST HOC twice over: the height was picked after a float scan of heights (optB.out).
6. referee/scratchC/ and referee/scratchD/: independent floats of e_D(tau), thresholds, K2, A.0, A.5, A.6 and timings.
7. The outputs of arbtime.py, uprobe.py and uprobe2.py were not saved; the DEV probes of spec section M (cc/dev/, below) replace them as the timing basis.
8. The float canaries in the spec.
9. (build seat) The pre-seal DEV probes in cc/dev/ and the m = 1 shakedown (lead-authorised, labelled DEV, at the A.2a parameters and the A.1 rerun): their numbers were seen by the build seat and the lead before the seal. The shakedown reproduced the published Delta value (see "DEV results").

## Spec, pins, instruments

- Spec (binding): cc-spec-symm-sealed.md = byte copy of proof/CC-SPEC-SYMM-v3.md plus the "Lead amendment before seal" block LA.1-LA.4 appended by the lead at sealing.
- Lemma: proof/LEMMA-L-SYMM-v3.md (hash taken by the lead at sealing). Speed plan (doctrine #33): proof/SPEEDUP-SYMM.md (cited; hash at sealing).
- Pinned inputs: uni/cc/CC-SPEC-sealed.md 40a43c57a8f382aa38c6aed2fb04f94c35c17efecd72291ed4c9c03dced51c8f; uni/proof/allk/CC-SPEC-ALLK.md b272b575ce8de31dc4164bd3483e93e9d56b66b6f3b9d0b480e89d2b63e5b7a6;
  symm/seats/compute/table.md 9edc674e789779549232284a38e9cf71551b80f8607680cdd4dcd09dbe7f17b3; sealed all-weight runner uni/cc_allk/cc_allk_run.py d6619cd1db4e0b1309eb6cbe5c93ac645ce6091528652850628c799138a75d0c and
  uni/cc/cc_run.py cff0af90adfa0d6ecda2efe8e19644a640ac5d343364c5c081961cc4e1e0678d (A.1 checks every one of these before it runs, on byte copies in a sandbox, so the sealed outputs in uni/ are never overwritten).
- Instruments (cc/): symm_engine.py, symm_theta.py, symm_controls.py, symm_tables.py, verdict_symm.py, run_symm.sh; hashes in symm_sha256.txt (written at pinning; the run's first gate checks it). Every output JSON carries instrument_sha256 (the combined hash) and the per-file hashes.
- No checkpoint / resume path exists in any instrument file (nothing to exercise; "resume_tested" does not apply).

## Seal fields

formula_ref: cc-spec-symm-sealed.md:18-112, cc-spec-symm-sealed.md:114-225, cc-spec-symm-sealed.md:279-320, lemma-symm-sealed.md:16-213, symm_engine.py:76-97, symm_engine.py:218-337, symm_engine.py:352-480, symm_engine.py:515-580, symm_engine.py:584-664, symm_engine.py:671-740, symm_engine.py:753-858, symm_engine.py:860-935, symm_engine.py:937-945, symm_engine.py:947-1114
calibrated_on: 4dc6ea6148 - the sealed all-weight instrument (A.1) and the published Delta value 0.49200767 are the positive controls; the A.2b constants are the sealed weight-2 ones of 0cd958b9d1
depends_on: 4dc6ea6148, 0cd958b9d1
null_not_symmetry: A.0 nulls N1-N4 change the Gamma shifts (nu forced 0 or 1; mu_1 = 11/2 -> 6), which changes the functional equation itself, not a sign or relabel; B.4 changes P by a wrong Gamma_R shift; B.5 replaces d_d by d_2 (wrong degree of the coefficients); B.6 removes the phase constant theta_m; B.7 breaks the tail rule; A.6 moves the abscissa below the lemma's range; B.1 and B.2 are method limits that must be reached
target_form: per row UP(cval_m) < T_m (thresholds above, rounded up from the float values by 1.4e-6 to 1e-5); bands [lo, hi] for A.1, A.2a, A.3 with UP(cval) certified inside; all checks on UP/LO of 256-bit balls
parameters: m = 1..16 at eta0 = 17 and m = 3..16 at eta0 = 12 (tables 1, 3); m = 17..280 by 21 envelope runs (table 2); (x_c, N0) = (2, 200) for m <= 32 and (4, 20000) for m >= 33; route B for the tables, route A for controls only; method U for every table run, method Q for A.2a/A.2b, A.3, A.5 Q side, B.1
instruments: symm_engine.py, symm_theta.py, symm_controls.py, symm_tables.py, verdict_symm.py, run_symm.sh
tolerances: Arb 256 bits; method Q rel_tol 2^-80, abs_tol 2^-160; radius rule 1e-20 relative (1e-3 relative below 1e-20); precision raise only for T_c, TL_c (check D0); A.0 mpmath 30 digits. Headroom: see "DEV results" (K2 max UP 2.40529 against 2.41; A.5 near/far ratios against 1.10/250)
ceiling: c_m -> 1/2 as the error budget eats the pull P_m; best possible per row is cval at Bud = 0 (e.g. m = 1: 0.49200 at the float e_L 0.0038 vs 0.49201 threshold); the method itself ends near m = 300 (S0 -> 1)
toy_model: m = 1 reproduces the published Delta bound 0.49200767 through the same engine (A.2a route B, A.3 route A) and through the sealed all-weight instrument (A.1)

tricks checked: `lab.py tricks --file bar-symm.md` run 2026-12-17 by the build seat. Matches: T6 ball-arithmetic certification (score 10; this IS the method, python-flint arb throughout), T10 Lean kernel check of a finite step (score 7; not used: the checks here are 256-bit interval inequalities over 384 cells, not a handful of finite statements; a later Lean pass on the K-check literals is possible), T5 exact recognition (5.75), T1 lattice census (5.5), T2 pictograph decoder (5.25): not applicable (no number-field recognition or lattice counting in this bar).

## DEV results (pre-seal checklist, spec section M; unscored, labelled DEV; files in cc/dev/)

All runs below carry plants {"DEV": true} and were made on the frozen instrument (combined sha 07720b67f8e2a47a808ec24e5eb46e8f56371c7e3b75c48f5ec297ae30bbd3fd) unless marked. e_D is always the Arb value from the build named in the row: method U (monotone upper sums), never the design seat's float.

| DEV | run | result | time |
|---|---|---|---|
| (i) | E(300,17,4,20000,B,U) | completed; K1-K7, D0 (256 bits, no raise needed), G1, D1, R0, block S, radius rule all pass; e_G 0.00274594, e_D 97.7860 (method U; the design float table has 96.19, a float of the same quantity; the U sums sit 1.7 percent above it, as A.5 expects), S0max 0.987877 (< 1: route B still alive at 300), e_R 2e-1395 | 37 s (first three cells 0.10 s each) |
| (i) | E(299,...) / E(298,...) | same list all pass; e_D 59.932 / 51.444 (U), S0max 0.98062 / 0.97736 | 40 s / 35 s |
| (ii) | E(34,17,2,200,B,U) (tail rule broken on purpose; plant flag tail_rule_broken set automatically) | all pass; e_G 0.0019989, e_D 0.069019 (U), S0max 0.078695 | 12 s |
| (iii) | E(17,17,2,200,B,Q) | all pass; e_G 0.00133192, e_D 0.0318061 (Q), S0max 0.0395335, 8834 integrals, max radius 2.5e-27 | 791 s on the frozen engine (first run 950 s, same numbers; cells 1.7-4.8 s) |
| (iii) | E(17,12,2,200,B,U) | all pass; e_G 0.00193009, e_D 0.328142 (U), S0max 0.266052 | 13 s |
| (iii)+ | E(17,17,2,200,B,U), the U partner of the Q run | e_G 0.00140144, e_D 0.0318270 (U). Per cell against Q: max UP(EG^U)/UP(EG^Q) = 1.05270 (cell 354), max UP(ED^U)/UP(ED^Q) = 1.00066 (cell 383), U dominates Q in every cell: A.5(a)-type headroom 1.9x on EG (band 1.10), 30x on ED (band 1.02) | 13 s |
| (iv) | K-checks alone at m = 330 | K1-K7 all pass; worst K2 UP 2.40529 against 2.41 (true sup 2 zeta(3) = 2.40411; inflation 0.0012 vs margin 0.0059: about 5x) | 1 s |
| (v) | symm_theta.py m = 1..8, NT = 1600 | every case PASS; largest abs(R - eps_m) = 5.8e-5 (m = 8, y = 1.7) against 5e-3; underflow rule fires at m = 1 (all three y; stops at n = 207/171, 244/145, 319/111) and m = 2 (y = 1.3, 1.7 on one side), nowhere for m >= 3. Run on symm_theta.py sha 6e2a015c (before the --dry flag was added; the computation path is the same, the frozen file is 120c5ea4) | m = 1..8: 12, 1183, 511, 431, 451, 516, 646, 720 s; total 4470 s |
| (vi) | A.5(b) rows m = 13 (2,200), m = 34 (4,20000), cells 0, 192, 383 | max near ratio 1.0528 / 1.0532 (<= 1.08 as required; band 1.10); max far ratio 2.090 / 1.723 (<= 200; band 250); U dominates Q in all 144 rows. See the A.5(b) far-row note below | 8 s / 27 s |
| (vii) | L.1: route A, m = 12, method Q, full run | G1 fails from cell 340 (44 cells), the run records every cell and reaches 383 (Glow - e0 = -0.000597 there); block S G1 passes | 463 s (frozen engine; first run 745 s) |
| (vii) | L.3: E(34,17,4,20000,B,U) with nu forced 0 scored as a table row | status REFUSED (a separate status, never counted as FAIL) | 33 s |
| (vii) | L.4: m = 330 must-fail, honest vs forced exception at cell 383 | honest: PASS (LO(S0) = 1.13842 > 1); forced exception: VOID | 7 s each |
| (vii) | run_symm.sh --dry, --dry --after, bash -n | every command (25 + 2) parse-checked to its first gate, rc 0 | 2 min |
| pin gate | scratch copy: symm_sha256.txt missing / one file tampered, scored (non-dry) run | both stop with "PIN GATE FAILED: no scored run", rc 3, no output (dev/DEV_pin_gate.log) | 1 s |
| B.7 at m = 64 (lead's request) | E(64,17,2,200,B,U) planted / E(64,17,4,20000,B,U) correct | planted: S0(383) = 0.604256 > 0.5 (bites; e_D 46.83); correct: S0max 0.152123 < 0.2 | 14 s / 35 s |
| A.5(b) plant (scribe item 1) | integral_rows with every far U multiplied by 300, m = 14 (2,200) and m = 33 (4,20000) | honest: PASS; planted: FAIL at all 8 far rows of cell 383 (ratios 400-626), under both the v3 rule and the proposed rule | 10 s / 30 s |
| shakedown (lead-authorised) | A.1 in a sandbox copy; A.2a parameters E(1,17,2,200,B,Q) Bud 0.01 | A.1: sealed checks all hold, c(12,1) = 0.49200766823303970650...; A.2: UP(cval) 0.4920076682330, e_L 0.0038073, P 0.80139265894; verdict exercise A.1, A.2a, A.2b, A.4, A.6, B.3, B.4, F PASS on the frozen instrument (dev/verdict_exercise2) | 64 s / 112 s |

Far-row note (A.5(b), scribe item 1). At cells 0 and 192 the far integrals are below method Q's absolute tolerance (true size about 1e-2694); Q returns a ball around 0 of radius about 1e-2576, so the band LO(Q) <= UP(U) <= 250 UP(Q) is passed whatever the size of U there: those 16 of 24 far rows per run are vacuous. Cell 383 carries the teeth (all 8 far rows have LO(Q) > 0 and ratios 1.7-2.1). PROPOSED AMENDMENT (the lead decides): "A far row counts only where LO(Q) > 0; a far row whose Q ball contains 0 is recorded VACUOUS and is never a pass; each of the four runs must have at least 8 counted far rows." The verdict script already implements this (A5_FAR_MIN = 8, verdict_symm.py score_A5b_runs).

POST HOC exposure added by the B.7 request: E(64,17,4,20000,B,U) is also the scored envelope run of block [33,64], class 0 mod 4, and the build seat ran the per-degree arithmetic on it once for timing: UP(cval_64) = 0.16221032 (threshold 0.16222), cval_62 = 0.1658578, cval_60 = 0.1697916. These numbers have been seen before the seal.

## Wall-time projection (recomputed from the DEV timings, spec section J)

Two processes. Measured: U runs 12-13 s (m <= 17), 35-40 s (m = 64..300); Q route B 112 s (m = 1), 950 s (m = 17); Q route A 745 s (m = 12); A.1 64 s; A.0 positives 4470 s.
- Stream 1 (A.0, T3, ENV (2,200), D.2 (2,200)): A.0 = 4470 s measured + nulls N1-N4 estimated from the positive case of the same degree (N1 500-1200, N2 430, N3 520, N4 510; not run: scored parameters) = 6400-7100 s; T3 14 x 13 s; envelopes 3 x 13 s; D.2 13 s. Total 6650-7350 s (1.85-2.05 h).
- Stream 2 (controls, T1, B.5, B.6, ENV (4,20000), D.2 (4,20000), B.7, B.2): A.1 64, A.2 112, A.3 110-150, A.5(a) 800-1000 (Q at m = 16), A.5(b) 50, B.1 1800-2400 (three route-A Q runs), T1 210, ENV 220-720, D.2 70-240, the rest under 200. Total 3600-4900 s (1.0-1.35 h).
- PERDEGREE 10-30 s (0.02 s per degree measured), verdict about 1 min.
Wall time: 1.9-2.1 h (range 1.8-2.4 h); stream 1 (A.0) is the critical path. The spec's 30-75 min for A.0 is too low by about 2x: m = 2 alone takes 20 min (tiny Meijer-G values near the float floor). Optional rebalance: move T3, ENV (2,200) and D.2 (2,200) to stream 2 (saves about 4 min). AFTER (unscored) adds about 20 min.

## Choices the build seat made where the spec was silent or ambiguous

1. Route A e_R uses the section 4.4 formulas as a stand-in (route A is a control route only).
2. B.5 (d_2 plant) replaces d_d by d_2 in the main sums and in T_c / TL_c (zeta^2 there).
3. A.2a also requires K, G1, D0, D1, R0 and the radius rule to pass (not only the three windows).
4. The per-cell radius rule covers EG, ED, S0, gA but not the per-cell E_R terms: under method Q the JH integrals far below abs_tol 2^-160 come back as zero-containing balls (e.g. cell 234, [+/- 1.2e-74]); E_R enters only through UP and e_R is still radius-checked. Without this choice A.2a would be an INSTRUMENT FAIL.
5. A.6 null: counted as failing when at least one cell has UP < 0 (3820 of 3840 do).
6. D.1, D.2 and A.5(a) use cells 0..383 only (block S excluded).
7. D.3 is a verdict-side comparison (wrong direction must be False), not an engine plant.
8. K2 scan is cached per process (7168 cells, same for every run in a process).
9. DEV (iii) second run used method U as the spec says (referee D wrote Q).
10. The L.1 demo uses method Q.
11. Balls are stored as 40-digit arb strings (str(radius=True)); no flint pickles.
12. "UP in band" is implemented with safe-side literals (UP <= LO(literal hi), LO >= UP(literal lo)).
13. A.1 runs on byte copies of the sealed files in a sandbox (an in-place run would overwrite the sealed outputs in uni/); pins are checked on the originals and the copies.
14. The mid-run guard projects from the first three cells; for Q runs this underestimates (cells 0-2 are the cheapest).
15. F.2 range: m = 1..306 and 320 at height 17, 3..16 at 12.
16. Headroom read as margin over inflation: K2 about 5x; A.5 near band: (1.10 - 1)/(1.053 - 1) = 1.9x (below 2x on that reading; the spec's own DEV (vi) test, near <= 1.08, is met); A.5 far at cell 383 about 120x; A.0 about 86x.
17. B.6 planted run uses cell_subset [383].
18. A.5(b) far rows: VACUOUS rule above (proposed; implemented).
19. The verdict gives REFUSED (planted table row), MISSING (input absent) and VOID (crashed must-fail) as their own statuses; a table line that cannot HOLD is named by its cause (FAILED only if some item FAILs). Detail strings are never truncated.
20. No checkpoint / resume path exists.
