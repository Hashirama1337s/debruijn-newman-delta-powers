# CC-SPEC-SYMM v3: certified computations for the Sym^m Delta bound (design and proof seat, round 3, 2026-12-17)

**v3 (v2 and v1 kept). Written to be sealed as it stands, AFTER the pre-seal checklist of section M has been run by the build seat and saved.**
Changes from v2 (referee D, REFEREE-D.md, "must change" 1-7; referee C needed no spec change): K2 cells refined on [1, 2] (v2's K2 would have failed in every case); A.0 with one truncation 1600 and an underflow rule (v2's A.0 would have crashed at m = 1);
method U now also for tables 1 and 3 (SPEEDUP-SYMM.md), Q kept for A.2a/A.2b, A.3, A.5 and B.1; at most 2 processes; A.5 rebuilt with per-integral rows, including m = 33 on (4, 20000); JH factor stated; N4 wording; B.6 two-sided; A.4 as UP(|P - Pref|);
section L (driver and verdict semantics) and section M (pre-seal DEV checklist) new; H extended. No budget, table threshold, block, node set or tail parameter changed.
Companion to proof/LEMMA-L-SYMM-v3.md (called [LS]). A second seat must be able to build the instrument from this file alone; the formulas of [LS] that the engine needs are repeated in section 1.
Changes from v1 (each asked for by referee A, referee B, the gate or the lead): A.0 theta-symmetry control with nulls; A.2 split; A.5 (two integration methods compared) and A.6 (guard for Re psi') new; B.1 wording; B.2 one break rule; B.3 with K1 bypassed; B.5 threshold 0.0175; B.6 relabelled;
block S fixed to closed forms (the v1 alternative is deleted); tail of e_D by the integration-by-parts formula of [LS] section 4; g31 := max(1, .); one switch point for (x_c, N0) at m >= 33; coverage check D.0; envelope rules; one scored definition of e_D;
POST HOC disclosure (H), pins and file names (I), runtime projection and SPEEDUP rule (J), complete list of scored items (K).

## 0. Conventions

Arb (python-flint), 256 bits. Every scored quantity is a ball; UP(x) := midpoint + radius, LO(x) := midpoint - radius. An upper-bound check uses UP, a lower-bound check uses LO, a "must exceed" check uses LO, a "must fail" item is stated with the side that makes the failure certain.
INSTRUMENT FAIL if a scored ball has radius above 1e-20 * max(1, |mid|) (for quantities below 1e-20: relative radius above 1e-3; e_R and the E-terms may be reported as "< 1e-300" when they underflow, which counts as 0 with radius 1e-300).
All Python under memcap 8. One JSON per run with every named quantity (midpoint, radius) and one PASS/FAIL per check. Decimals called "canary" or "float" are not thresholds. Thresholds are rounded in the safe direction. Nothing here evaluates an L-function, except the float control A.0.

## 1. The engine E(m, eta0, x_c, N0, route, method)

Inputs: integer m >= 1; rational eta0; x_c in {2, 4}; integer N0; route in {B, A}; method in {Q, U}. Route B is the proof; route A (the published recentring with the phase kept) exists only for controls. Method Q: certified adaptive integration; method U: monotone upper sums (1.6).
**Fixed rule for the tail parameters: (x_c, N0) = (2, 200) for m <= 32 and (4, 20000) for m >= 33** (the two planted or control runs that break this rule say so). **Fixed rule for the method: U for every run of tables 1, 2, 3 and for B.2, B.5, B.6, B.7; Q only for A.2a/A.2b, A.3, B.1 and the Q side of A.5** (A.5 compares the two methods; reasons in proof/SPEEDUP-SYMM.md).

1.1 Gamma data. J_m := {m, m-2, ...} (j >= 1); mu_j := 11 j/2 (exact); n_C := |J_m|; for m even n_R := 1 and nu := (m/2) mod 2; for m odd n_R := 0. d := m + 1. theta_m := d pi/4.
One function gamma_data(m) returns (list of mu_j, n_R, nu); the engine and the control A.0 must both call this same function.
1.2 Real functions of a positive ball x (psi = digamma, psi' = trigamma, psi'' = tetragamma):
  g(x) := sum_j [log 2 - (x + mu_j) log 2pi + lgamma(x + mu_j)] + n_R [-(x + nu)/2 * log pi + lgamma((x + nu)/2)];
  g1(x) := sum_j [psi(x + mu_j) - log 2pi] + n_R (1/2)[psi((x + nu)/2) - log pi];
  g2(x) := sum_j psi'(x + mu_j) + n_R (1/4) psi'((x + nu)/2);
  q2(x) := sum_j |psi''(x + mu_j)| + n_R (1/8)|psi''((x + nu)/2)|.
1.3 Parameters: sigma1 := (1 + eta0)/2; c := sigma1 - x_c; h := sigma1 + 1/2; xm := max(7/2, x_c); R := 30; L := 40; t0 := c + L; LN := log(N0 + 1). P := g1(sigma1); p1 := g2(sigma1).
1.4 Remainders (closed forms; all >= 0 and nondecreasing in their argument):
  om_plus(rho) := g(sigma1) + rho g1(sigma1) + (rho^2/2) g2(sigma1) - g(sigma1 + rho),  rho >= 0;
  om_minus(t) := g(sigma1 - t) - g(sigma1) + t g1(sigma1) - (t^2/2) g2(sigma1),  0 <= t <= c;
  om_far(t) := g(x_c) - g(x_c + t) + t g1(x_c + t) - (t^2/2) g2(x_c + t),  t >= c;
  om1_plus(rho) := rho g2(sigma1) - (g1(sigma1 + rho) - g1(sigma1));   om1_minus(t) := g1(sigma1) - t g2(sigma1) - g1(sigma1 - t);   om1_far(t) := g1(x_c + t) - g1(x_c) - t g2(x_c + t).
  omc := om_minus(c); om1c := om1_minus(c).
1.5 Constants: a_far := 1/2 + 0.61 n_R; K_S := max(UP(p1)/2, UP(omc), UP(omc)/c^2 + a_far/c + 1/44); K1_S := max(UP(p1), UP(om1c)/c, 2 a_far/c + 1/11); c1 := max(UP(q2(sigma1))/6, UP(om_minus(1))).
1.6 **Integrals.** Every integral in this file has the form I = int_a^b x^j exp(-B x^2 + s Lg x) W(x) dx with a < b exact rationals, j in {0, 1}, B a positive ball, s in {-1, 0, +1}, Lg >= 0, and W one of the nonnegative nondecreasing functions
  expm1(om_minus), expm1(om_plus), exp(om_minus), exp(om_plus), exp(om_far), om1_minus exp(om_minus), om1_plus exp(om_plus), om1_far exp(om_far).
  **Method Q:** acb.integral of the holomorphic integrand, rel_tol 2^-80, abs_tol 2^-160; the result is the returned ball.
  **Method U:** NODES := {0} + {2^e (1 + k/64) : e = -12, ..., 5; k = 0, ..., 63} + {64} (exact dyadic rationals). The partition of [a, b] is a, the nodes strictly between a and b, and b. For consecutive points x_i < x_{i+1}:
    E_i := max(-B x_i^2 + s Lg x_i, -B x_{i+1}^2 + s Lg x_{i+1}), and in addition, when s = +1 and the vertex Lg/(2B) is not certainly outside [x_i, x_{i+1}], E_i := max(E_i, Lg^2/(4B));
    U := sum_i (x_{i+1} - x_i) x_{i+1}^j exp(UP(E_i)) UP(W(x_{i+1})).
  U is an upper bound for I (W nondecreasing; the exponent is concave in x). The values W(x) at the nodes do not depend on tau: compute them once per run.
1.7 Named integrals at a ball B (n = 1 everywhere; "Cp(B)" := exp(-a R^2)/(2a) with a := B - UP(p1)/2, requiring LO(a) >= 0.3; "D2(B, j)" := exp(omc - a_far c - c^2/44) exp(-a' t0^2 + a_far t0) (t0 + 1)^j/(2 a' t0 - a_far) with a' := B - 1/44, requiring LO(2 a' t0 - a_far) >= 1):
  EPS(j, B) := int_0^c t^j e^{-B t^2} expm1(om_minus(t)) dt + int_0^R rho^j e^{-B rho^2} expm1(om_plus(rho)) d rho + Cp(B) + int_c^{t0} t^j e^{-B t^2} exp(om_far(t)) dt + D2(B, j);
  JF(j, B) := int_0^c t^j e^{-B t^2} exp(om_minus(t)) dt + int_0^R rho^j e^{-B rho^2} exp(om_plus(rho)) d rho + Cp(B) + int_c^{t0} t^j e^{-B t^2} exp(om_far(t)) dt + D2(B, j);
  JH(j, B) := 2^j * int_{h/2}^R rho^j e^{-B rho^2} exp(om_plus(rho)) d rho + 2 Cp(B)   (so JH(1, B) is 2 times the j = 1 integral of the form 1.6, plus 2 Cp);
  I0(B) := (N0+1)^{-c} [ int_0^c e^{-B t^2 + LN t} exp(om_minus(t)) dt + int_0^R e^{-B rho^2 - LN rho} exp(om_plus(rho)) d rho + exp(-a R^2)/(2 a R) ];
  Iw(B) := (N0+1)^{-c} [ int_0^c e^{-B t^2 + LN t} om1_minus(t) exp(om_minus(t)) dt + int_0^R e^{-B rho^2 - LN rho} om1_plus(rho) exp(om_plus(rho)) d rho + UP(p1) Cp(B) ];
  F0(B) := int_c^{t0} e^{-B t^2} exp(om_far(t)) dt + D2(B, 0);   Fw(B) := int_c^{t0} e^{-B t^2} om1_far(t) exp(om_far(t)) dt + K1_S D2(B, 1);
  Bd(B) := exp(-B c^2 + omc).
  Canaries (m = 1, eta0 = 17, B = 1.9643, method Q): EPS(0) = 2.2056e-4, EPS(1) = 2.0932e-4. Method U gives values larger by a factor about 1.04 (EPS(0)) and 1.05 (EPS(1)) (float, scratch/uprobe2.py).

## 2. K-checks (run first; any FAIL stops the case)

| id | check |
|---|---|
| K1 | LO(P) > 0; UP(p1) < 2; sigma1 >= xm + 1 (exact); LO((sigma1 - xm) P) >= 1; c >= 1 (exact); eta0^2 >= 5 (exact) |
| K2 | sup of X^2 |psi''(X)| on [1, 50] <= 2.41: closed cells of width 1/4096 on [1, 2] and of width 1/64 on [2, 50] (7168 cells), each evaluated as a ball (referee D, FLOAT of the Arb scan: max UP 2.40529; with width 1/64 near X = 1 the ball evaluation gives 2.4798 and fails). For X >= 50 the bound 1 + 2/X of [LS] (1.5) applies; nothing is computed there |
| K3 | UP(c1) <= 1; with t := 1/128, kappa := 1 - UP(p1)/256, bS := 128 kappa: bS/2 > K_S + 1 and kappa' := kappa - K_S/128 > 0 |
| K4 | for rho in {1/4, 1, 4, 16}: UP(om_plus(rho)) <= LO(min(q2(sigma1) rho^3/6, p1 rho^2/2)) and UP(om1_plus(rho)) <= LO(p1 rho) |
| K5 | for t in {c + 1, c + 4, c + 16, c + 64}: UP(om_far(t)) <= LO(omc + a_far (t - c) + (t^2 - c^2)/44) and UP(om1_far(t)) <= LO(om1c + (2 a_far/c + 1/11)(t - c)) |
| K6 | continuity: |om_far(c) - om_minus(c)| <= 1e-60 and |om1_far(c) - om1_minus(c)| <= 1e-60 |
| K7 | for the largest tau cell (th = 1/2): 2 bm c >= a_far + c/22 (so Bd is the supremum of the far Gaussian); LO(bm/2 - UP(p1)/2) >= 0.3 |
K4-K6 are instrument checks of identities proved in [LS]; they can fail only if the closed forms are coded wrongly.

## 3. The tau cover

Block S = (0, 1/128]. Grid q := 2^(1/64); cells k = 0..383 with tl_k := 2^(-7 + k/64), th_k := 2^(-7 + (k+1)/64), th_383 = 1/2 exactly; tl, th as balls used on their unfavourable side. Per cell:
  bm := 1/th - UP(p1)/2;  betaM := 1/tl + UP(p1)/2;  twot := 2/tl;  den := 1/(1 - UP(p1) th/2);
  route B: Glow := sqrt(pi/betaM);  m0 := 0.      route A: Glow := sqrt(pi/betaM) exp(-theta_m^2/(4 bm));  m0 := theta_m/(2 bm).

## 4. Per cell: e_G, e_D, g_A, e_R

4.1 e0 := EPS(0, bm), e1 := EPS(1, bm). **Check G1: LO(Glow - e0) > 0.**  EG_k := twot (e1 + m0 e0)/(Glow - e0).
4.2 h0 := EPS(0, bm/2), h1 := EPS(1, bm/2); kap0 := 1/(1 - e0/Glow); W := twot (h1 + m0 h0)/Glow; V := h0/Glow. d_d(n) exact integers for n <= N0 (multiplicative, d_d(p^a) = binom(a + d - 1, d - 1)). Ln := log n.
  gg(n) := exp(Ln^2/(4 bm)); kk(n) := exp(Ln^2/(2 bm));
  main1 := sum_{n=2}^{N0} d_d(n) n^-sigma1 [ den Ln gg(n) + W kk(n) + EG_k (gg(n) + V kk(n)) ];   main0 := sum_{n=2}^{N0} d_d(n) n^-sigma1 [ gg(n) + V kk(n) ];
  T_c := zeta(x_c)^d - sum_{n=1}^{N0} d_d(n) n^-x_c;   TL_c := d (-zeta'(x_c)) zeta(x_c)^(d-1) - sum_{n=2}^{N0} d_d(n) Ln n^-x_c   (zeta and zeta' as Arb balls, e.g. arb_series zeta; canary zeta'(4) = -0.0689112658961254).
  **Check D0: LO(T_c) >= 0, LO(TL_c) >= 0, and both radii <= 1e-20 * max(1, mid)** (differences of large numbers: raise the working precision for these two quantities until the check passes; this is the only place where precision may be raised).
  tail0 := T_c (I0(bm) + F0(bm))/Glow;
  tail1 := { den [ TL_c (I0(bm) + F0(bm)) + T_c (Iw(bm) + Fw(bm) + Bd(bm)) ] + (twot m0 + EG_k) T_c (I0(bm) + F0(bm)) }/Glow;
  S1 := kap0 (main1 + tail1);   S0 := kap0 (main0 + tail0).   **Check D1: UP(S0) < 1.**   **ED_k := S1/(1 - S0). This is the one scored definition of the Dirichlet error** ([LS] section 4).
4.3 gA_k := (Glow - e0)(1 - S0)/sqrt(pi th).
4.4 (route B only) Z_d := zeta(3/2)^d; Rrefl := exp(g(3/2) - g(3/2 + eta0)); **g31 := max(1, exp(g(3/2) - g(sigma1)))**; gam2 := exp(g(7/2) - g(3/2));
  kaps := Z_d max(1, 1/gam2) exp(max(g(3/2), g(xm)) - g(sigma1)); **P2 := max(P, 2h (1 - UP(p1)/4)) with the p1 and P of the degree m itself** (also inside an envelope run); Th := theta_m + EG_k + ED_k;
  Ea1_k := Z_d Rrefl [ twot JH(1, bm) + (h/tl + theta_m + Th) JH(0, bm) ]/(sqrt(pi tl) gA_k);
  Ea2_k := Z_d g31 exp(-h P2) [ (P2/(1 - UP(p1)/4)) (2 JF(0, bm) + (2/h) JF(1, bm)) + (theta_m + Th) JF(0, bm) ]/(sqrt(pi tl) gA_k);
  Eb_k := kaps [ twot h + theta_m + Th + P/(1 - UP(p1)/4) ] (th/(2c)) exp(-c^2/th)/(sqrt(pi tl) gA_k);
  ER_k := max(Ea1_k, Ea2_k) + Eb_k.

## 5. Block S (tau <= t = 1/128): closed forms only

  gS := (1 + UP(p1)/256)^(-1/2); GlowS := sqrt(pi t) gS (route A: times exp(-theta_m^2/(4 bS)), and m0S := theta_m/(2 bS)); ts(B) := exp(-(B - K_S))/(B - K_S);
  e0S := 2 c1/bS^2 + ts(bS); e1S := 2 c1 Gamma(5/2)/bS^(5/2) + ts(bS); h0S, h1S: the same two formulas at B = bS/2. **Check G1 for block S: LO(GlowS - e0S) > 0.**
  EG_S := 256 (e1S + m0S e0S)/(GlowS - e0S); kap0S := 1/(1 - e0S/GlowS); W_S := 256 (h1S + m0S h0S)/GlowS; V_S := h0S/GlowS; den_S := 1/kappa; gg, kk with bS in place of bm;
  main1_S, main0_S: the sums of 4.2 with (den_S, W_S, V_S, EG_S, bS);
  Ex := exp(c1) (N0+1)^(-c) exp(LN^2/(2 (bS - K_S)));  Gx := exp(-(bS - K_S) c^2);
  IS0 := Ex sqrt(2/kappa')/gS;   ISw := K1_S Ex 2 sqrt(t)/(kappa' sqrt(pi) gS);   FS0 := Gx/(2 (bS - K_S) c sqrt(pi t) gS);   FSw := K1_S Gx/(2 (bS - K_S) sqrt(pi t) gS);   BdS := Gx/(sqrt(pi t) gS)
  (these five already contain the division by Glow);
  tail0_S := T_c (IS0 + FS0);   tail1_S := den_S [ TL_c (IS0 + FS0) + T_c (ISw + FSw + BdS) ] + (256 m0S + EG_S) T_c (IS0 + FS0);
  S1_S := kap0S (main1_S + tail1_S); S0_S := kap0S (main0_S + tail0_S); **Check D1 for block S**; ED_S := S1_S/(1 - S0_S); gA_S := (GlowS - e0S)(1 - S0_S)/sqrt(pi t);
  JH at B = bS by the cell method of the run (1.7); JF0S := exp(c1) sqrt(pi/(bS - K_S)); JF1S := exp(c1)/(bS - K_S);
  Ea1_S, Ea2_S, Eb_S, ER_S: the formulas of 4.4 with tl = th = t, twot = 256, (EG_S, ED_S, gA_S), JH(., bS), JF0S, JF1S.
  Justification ([LS] sections 3, 4, 5 and the sealed weight-2 spec): each expression is a bound valid for every tau <= t because every numerator, divided by sqrt(tau), is nondecreasing in tau on (0, t] and Glow/sqrt(tau) is nonincreasing. There is no alternative treatment of small tau in this spec.

## 6. Outputs and the number

6.1 e_G := max(EG_S, max_k EG_k); e_D := max(ED_S, max_k ED_k); S0max := max; gAmin := min; rem0 := max(ER_S, max_k ER_k); **Check R0: UP(rem0) <= 1e-9.** e_R := rem0/(1 - rem0); e_L := e_G + e_D + e_R.
6.2 For a case (m, eta0) with budget Bud: **Check L1: UP(e_L) <= Bud.**  G0 := (P - Bud)/(2 eta0) - 2/(eta0^2 - 1);  **Check L2: LO(G0) > 0.**  cval := log(1 + 2 G0)/(4 G0);  **Check L3: UP(cval) < T** (where a threshold T is given).
  Also print cval at the measured e_L (information only, never a claim).

## A. Positive controls (scored first; a FAIL in A.0, A.1, A.2a, A.3, A.4, A.5 or A.6 voids everything; A.2b is a separate prediction)

**A.0 Theta symmetry (float, mpmath 30 digits; run before any Arb run; own code in the instrument, file symm_theta.py; the gate's scripts are not imported).**
  **Truncation: NT := 1600 for every m and every null.** tau(n) for n <= 1600 as exact integers (assert tau(1) = 1, tau(2) = -24, tau(3) = 252, tau(6) = -6048, tau(11) = 534612). For each prime p <= NT: th_p := acos(tau(p)/(2 p^(11/2))); the local coefficients of Sym^m are the complete homogeneous sums h_k of e^{i (m - 2i) th_p}, i = 0..m (real parts); a_n multiplicative.
  Shifts from gamma_data(m): the list M := {mu_j, mu_j + 1 for j in J_m} plus {nu} if m is even (d numbers; Gamma_C(s + mu) = Gamma_R(s + mu) Gamma_R(s + mu + 1)). W(x) := MeijerG^{d,0}_{0,d}(pi^d x^2 | M/2) (mpmath.meijerg([[],[]], [M/2, []], pi^d x^2)).
  theta(y) := sum_{n=1}^{NT} a_n W(n y). **Underflow rule: if meijerg raises at term n and |W((n-1) y)| < 1e-300, that term and all later terms on that side count as 0 and the stop index is printed; otherwise INSTRUMENT FAIL.** No other early stop. Print R at 800 and 1600 (information; only the value at 1600 is scored).
  (mpmath's Meijer G raises once W is far below the float range: from n = 111 at m = 1, y = 1.7, referee D.) R(y) := theta(1/y)/(y theta(y)) for y in {1.1, 1.3, 1.7}. eps_m := -1 for m = 3, 5 mod 8, +1 otherwise.
  **PASS iff for m = 1, ..., 8 and the three y: |R(y) - eps_m| <= 5e-3** (expected: +1, +1, -1, +1, -1, +1, +1, +1).
  **Four nulls, each must FAIL the symmetry: max over the three y of |R - 1| > 0.05 and max over the three y of |R + 1| > 0.05,** for: (N1) m = 2 with nu forced to 0; (N2) m = 4 with nu forced to 1; (N3) m = 6 with nu forced to 0; (N4) m = 3 with mu_1 = 11/2 replaced by 6 inside gamma_data, so that M = {6, 7, 33/2, 35/2} (the gate's Gamma_C(s + 6) null).
  Float reference (gate, truncation 400): m = 7 gives 1.00004677, 1.00006821, 0.99866475; nulls N1 1.214, 1.728, 3.341; N2 0.898, 0.736, 0.497; N3 0.988, 0.965, 0.918 (smallest deviation 0.0817); N4 -13.62, -1.779, -1.179. This seat's probe (scratch/thetaprobe.out, own code): m = 7 at truncation 800: 1.00000010, 1.00000080, 1.00001287. m = 8: at truncation 400: 1.0083, 1.0300, 1.1463 (would fail: the series is not yet converged, which is why the truncation is fixed per degree);
  at 800: 0.99990, 0.99946, 0.99377 (the last misses 5e-3); at 1200: 0.99998, 0.99988, 0.99831; at 1600: 0.9999996, 0.9999971, 0.9999425. At the single truncation 1600 the gate threshold 5e-3 is met with a margin of a factor 80 at m = 8 and far more below. Referee D reproduced the m = 8 values and found N3 = 0.918270123 at 800, 1200 and 1600 (the null deviation 0.0817 is not a truncation effect).
A.1 **Sealed instrument.** Re-run the sealed all-weight instrument (seal 4dc6ea6148; specs pinned in section I) at (k, N) = (12, 1) unchanged. PASS iff all its checks pass and UP(c(12, 1)) lies in [0.49200766, 0.49200767].
A.2a **New engine at m = 1.** E(1, 17, 2, 200, B, Q) with Bud = 0.01. PASS iff: P in [0.80139265, 0.80139266]; UP(e_L) <= 0.01; UP(cval) in [0.49200766, 0.49200767] (the published Delta value reproduced).
A.2b **Separate prediction "sharper constants at degree 2" (scored on its own; a FAIL here does not void anything else):** in the run of A.2a, UP(e_G) <= 0.0034368, UP(e_D) <= 0.0032346, UP(e_R) <= 1e-20. (Canaries 0.00067, 0.00312, 1.0e-24. The two constants are the sealed all-weight ones, which belong to the abscissa 19/2; the comparison is a prediction about the new engine, not a like-for-like sharpening.)
A.3 **Route A at m = 1:** E(1, 17, 2, 200, A, Q) with Bud = 0.01 passes G1, D0, D1, L1, L2 and UP(cval) lies in [0.49200766, 0.49200767] (canaries e_G = 0.00131, e_D = 0.00314).
A.4 **P against the computing seat's Arb table** (same formula, so this is a transcription check, not an independent one; A.0 is the independent check). For m = 1..16: UP(|P - Pref_m|) <= 1e-16 with Pref_m :=
  0.80139265893964063866, 1.3133408171240037166, 2.1824580654142149216, 2.8346118456973806573, 3.9281320833272352474, 4.7810757682614531097, 5.9404214793642832502, 6.8454036166118881702,
  8.1629998089054735714, 9.2172001600429146376, 10.55923799843455429, 11.631506354915614521, 13.103394076937752542, 14.300774735108152862, 15.776381548537370732, 16.973821780316580367.
A.5 **Method U against method Q.** U must dominate Q and must not be wasteful where it matters.
  (a) Full cover at m = 16: E(16, 17, 2, 200, B, Q) and E(16, 17, 2, 200, B, U); for every cell k: LO(EG_k^Q) <= UP(EG_k^U) <= 1.10 UP(EG_k^Q) and LO(ED_k^Q) <= UP(ED_k^U) <= 1.02 UP(ED_k^Q).
  (b) Per-integral rows at cells 0, 192, 383, for m = 14, 15, 16 on (2, 200) and m = 33 on (4, 20000) (route B, eta0 = 17), each integral computed by both methods (the closed tails Cp, D2 are excluded from both sides):
    near rows, band **LO(Q) <= UP(U) <= 1.10 UP(Q)**: the [0, c] piece and the [0, R] piece of EPS(j, bm) and EPS(j, bm/2), j = 0, 1 (8 rows); the same two pieces of JF(j, bm) (4 rows); the two integrals of I0(bm) and the two of Iw(bm) (4 rows);
    far rows, band **LO(Q) <= UP(U) <= 250 UP(Q)**: the [c, t0] piece of EPS(j, bm) and EPS(j, bm/2) (4 rows); the integral of JH(j, bm) (2 rows); the integrals of F0(bm) and Fw(bm) (2 rows).
  24 rows x 3 cells x 4 degrees = 288 rows. Float reference (scratch/a5probe.out, mpmath): near rows 1.006 to 1.054 in every case; far rows 1.33 to 114 (largest at cell 0, where the integrand falls by e^{-111} across the first node interval; these integrals are below e^{-3000} there and the waste is harmless).
  The far band is wide because the upper sum is crude on a steep Gaussian edge; its lower side (domination) is the part with teeth. The ED half of (a) has little power (ED is dominated by the exact sums: referee D measured ED^U/ED^Q = 1.00001 to 1.00098); the rows of (b) are what test each integral.
A.6 **Guard for [LS] (1.2'):** for the 3840 cells [i/64, (i+1)/64], i = 0..3839: LO(Re psi'(3/4 + i*cell)) > 0 (ball evaluation of the trigamma function at complex ball argument); and the exact rational check 3/4 - 1/2 - 1/(6 * 3/4) = 1/36 > 0, which covers |t| >= 60 by (1.2').
  Float reference: the smallest value on [0, 60] is 6.94e-5, at t = 60. **Null: the same scan at abscissa 1/4 must FAIL** (some cell with UP(Re psi') < 0; float minimum -1.03).

## B. Negative controls, planted errors, must-fail items (each must behave as stated; otherwise INSTRUMENT FAIL)

B.1 **The published recentring stops at m = 9 (with (HL) required on the whole range (0, 1/2]).** E(10, 17, 2, 200, A, Q): Check G1 must FAIL in cell 383, certified as UP(Glow - e0) < 0 (float at tau = 1/2: Glow = 6.7e-5, e0 = 5.1e-4).
  E(9, 17, 2, 200, A, Q): cell 383 must FAIL, certified as either UP(Glow - e0) < 0, or LO(Glow - e0) > 0 and LO(S0) > 1 (float: the second, S0 = 5.2, with Glow = 3.84e-4 against e0 = 3.76e-4). E(7, 17, 2, 200, A, Q) with Bud = 0.75 must PASS G1, D1, L1, L2 (float e_L = 0.62): the route-A engine is not simply broken.
  m = 8 on route A: run and report only (float 0.49806 with G0 = 0.004: an artefact; never scored, never quoted as a bound). Statement supported: no bound at m = 9, 10. "All m >= 9" is not scored.
B.2 **Route B stops near m = 300: one rule.** Scored: E(320, 17, 4, 20000, B, U): K-checks pass and Check D1 must FAIL in cell 383 with LO(S0) > 1 (float 1.087; leading term alone 1.0825).
  Descriptive, NOT scored, FLOAT-labelled in any write-up: E(m, 17, 4, 20000, B, U) for m = 300, ..., 306: report UP(S0max) and whether D1 passes. No bisection result is scored (near the edge the certified answer depends on the cell grid, and S0 is monotone in m only within a class).
B.3 **Height too low.** E(1, 5, 2, 200, B, Q): (a) K1 must FAIL (sigma1 = 3 < xm + 1 = 9/2). (b) With K1 bypassed and nothing but P and section 6.2 evaluated at Bud = 0: UP(G0) < 0, so L2 must FAIL; window G0 in [-0.0592, -0.0590] (float P = 0.24221, G0 = -0.0591).
B.4 **Planted P1 (wrong Gamma_R shift):** m = 2 with nu forced to 0: the window check P in [1.31334081, 1.31334082] must FAIL (planted value 1.25472).
B.5 **Planted P2 (degree-2 coefficients at degree 13):** E(12, 17, 2, 200, B, U) with d_d(n) replaced by d_2(n): the check LO(e_D) >= 0.0175 must FAIL, certified as UP(e_D) < 0.0175. In the correct run of table 1 (same method) the same check must PASS (the n = 2 term alone is 13 ln 2/512 = 0.01759944...).
B.6 **Constant-reading check (not a phase null), two-sided:** in the correct table-1 run at m = 12: theta_12 lies in [10.21017612, 10.21017613] (13 pi/4) and LO(Th) >= 10.21 in cell 383; with theta_m forced to 0 (cell 383 only, method U): UP(Th) < 10.21.
B.7 **Planted P4 (wrong tail parameters):** E(64, 17, 2, 200, B, U) (the rule of section 1 broken on purpose): LO(S0) > 0.5 in cell 383 (float 0.596). The correct run E(64, 17, 4, 20000, B, U) (table 2) must have UP(S0max) < 0.2 (float 0.152).

## C. Table 1: per-degree runs E(m, 17, 2, 200, B, U), m = 1..16

PASS for a row iff K1-K7, G1, D0, D1, R0, L1, L2, L3 pass and P lies in [P_m - 1e-8, P_m + 1e-8] with P_m the table entry.

| m | P_m | Bud | T (threshold for UP(cval)) | float e_L | float cval at Bud |
|---|---|---|---|---|---|
| 1 | 0.80139266 | 0.01 | 0.49201 | 0.00380 | 0.49200767 |
| 2 | 1.31334082 | 0.01 | 0.48494 | 0.00596 | 0.48493285 |
| 3 | 2.18245807 | 0.01 | 0.47352 | 0.00730 | 0.47351727 |
| 4 | 2.83461185 | 0.02 | 0.46553 | 0.00975 | 0.46552599 |
| 5 | 3.92813208 | 0.02 | 0.45271 | 0.01079 | 0.45270065 |
| 6 | 4.78107577 | 0.02 | 0.44332 | 0.01303 | 0.44331850 |
| 7 | 5.94042148 | 0.02 | 0.43135 | 0.01434 | 0.43134721 |
| 8 | 6.84540362 | 0.03 | 0.42267 | 0.01695 | 0.42266279 |
| 9 | 8.16299981 | 0.03 | 0.41067 | 0.01794 | 0.41066816 |
| 10 | 9.21720016 | 0.03 | 0.40169 | 0.02031 | 0.40168319 |
| 11 | 10.55923800 | 0.03 | 0.39095 | 0.02162 | 0.39094858 |
| 12 | 11.63150635 | 0.04 | 0.38296 | 0.02441 | 0.38295750 |
| 13 | 13.10339408 | 0.04 | 0.37255 | 0.02537 | 0.37254861 |
| 14 | 14.30077474 | 0.04 | 0.36460 | 0.02789 | 0.36459611 |
| 15 | 15.77638155 | 0.04 | 0.35537 | 0.02920 | 0.35536787 |
| 16 | 16.97382178 | 0.04 | 0.34831 | 0.03218 | 0.34830168 |
Margins of T over the float cval are between 1.4e-6 and 9.3e-6; they come from rounding only (cval is a function of P and Bud alone once L1 passes).
**Output C.max: PASS iff max over m = 1..16 of UP(cval) is attained at m = 1 and is < 0.49201, and UP(cval_{m+1}) < LO(cval_m) for m = 1..15.**

## D. Table 2: 17 <= m <= 280, eta0 = 17, route B, method U, by envelopes ([LS] section 7, rules E1-E6)

Blocks and budgets: [17, 32]: 0.10;  [33, 64]: 0.20;  [65, 100]: 0.40;  [101, 160]: 1.0;  [161, 200]: 1.8;  [201, 250]: 6.0;  [251, 280]: 20. Classes: odd; 0 mod 4; 2 mod 4. Tail parameters by the rule of section 1 (so block [17, 32] runs on (2, 200), all others on (4, 20000); no block contains both 32 and 33).
Envelope runs, 21 in all, at the largest member m_K of each class in each block:
  [17, 32]: 31, 32, 30;  [33, 64]: 63, 64, 62;  [65, 100]: 99, 100, 98;  [101, 160]: 159, 160, 158;  [161, 200]: 199, 200, 198;  [201, 250]: 249, 248, 250;  [251, 280]: 279, 280, 278   (odd; 0 mod 4; 2 mod 4).
**D.0 Coverage (exact integer check, scored):** every m in 17..280 lies in exactly one block, has exactly one class, and its (block, class) pair has an envelope run with m_K >= m and m_K = m mod 2, and m_K = m mod 4 when m is even; the 264 degrees are all assigned and the 21 pairs are all nonempty.
Each envelope run E(m_K, 17, x_c, N0, B, U) executes sections 1-5 once (K-checks, G1, D0, D1 included) and stores per cell and for block S: EG, ED, S0, gA, JH(0), JH(1), JF(0), JF(1), and bm, tl, th.
Then for every m in the block and class (per-degree arithmetic, no integrals): K1; P_m; the closed forms Z_d, Rrefl, g31, gam2, kaps, P2, theta_m of degree m; ER per cell by 4.4 and section 5 with the envelope's EG, ED, gA, JH, JF; Check R0;
  e_L(m) := eG^env + eD^env + e_R(m); L1 against the block budget; L2; cval_m from P_m and the block budget. No monotonicity of cval in m is used.
Envelope canaries (float; e_L and S0max at m_K): 31: 0.0629, 0.072; 32: 0.0667, 0.074; 30: 0.0615, 0.069; 63: 0.1496, 0.149; 64: 0.1554, 0.152; 62: 0.1480, 0.147; 99: 0.2907, 0.245; 100: 0.3001, 0.248; 98: 0.2888, 0.242; 159: 0.7217, 0.425; 160: 0.7435, 0.429; 158: 0.7180, 0.423;
  199: 1.326, 0.563; 200: 1.370, 0.567; 198: 1.318, 0.560; 249: 3.440, 0.757; 248: 3.426, 0.754; 250: 3.570, 0.762; 279: 9.058, 0.887; 280: 9.814, 0.894; 278: 8.824, 0.884. (Method U and the cell rounding add a few per cent to e_G and little to e_D.)
**Envelope controls.** D.1 (from the table-1 runs, method U) per cell: UP(EG_k), UP(ED_k) at m are <= UP at the next larger member of the class plus 1e-30, along 4, 8, 12, 16; along 2, 6, 10, 14; along 1, 3, ..., 15.
D.2 one off-end check per block: a full run E(m, 17, x_c, N0, B, U) at the smallest degree of the block, m = 17, 33, 65, 101, 161, 201, 251 (all odd): per cell UP(EG_k), UP(ED_k) <= the odd-class envelope values of that block plus 1e-30.
D.3 negative control: the comparison of D.1 in the wrong direction between m = 16 and m = 4 (value at 16 <= value at 4 for ED in cell 383) must FAIL.
D.4 (monotone pull) LO(P_{m+1}) > UP(P_m) for m = 1..299.
**Thresholds (L3) at 14 named degrees** (float cval at the budget in brackets): m = 17: 0.33978 (0.33977392); 32: 0.25265 (0.25264899); 33: 0.24812 (0.24811004); 64: 0.16222 (0.16221032); 65: 0.16044 (0.16043651); 100: 0.11607 (0.11606618);
  101: 0.11533 (0.11532711); 160: 0.07920 (0.07919797); 161: 0.07889 (0.07888558); 200: 0.06555 (0.06554583); 201: 0.06571 (0.06570256); 250: 0.05423 (0.05422737); 251: 0.05504 (0.05503841); 280: 0.04984 (0.04983003).
**Staircase (covers every m; scored). PASS iff** max_{17 <= m <= 280} UP(cval_m) < 0.33978; max_{32 <= m <= 280} < 0.25265; max_{64 <= m <= 280} < 0.16222; max_{100 <= m <= 280} < 0.11607; max_{160 <= m <= 280} < 0.07920; max_{201 <= m <= 280} < 0.06571.
No other per-degree threshold exists; every cval_m is printed. A block that fails L1 is FAILED for that block; other blocks stand; the staircase lines touching it fail.
**Stretch block [281, 300], Bud = 150, not part of any claim:** envelope runs at 299, 300, 298; report (float at 300: e_L = 96, S0 = 0.988). Any FAIL here is recorded as "method limit reached" and does not affect the verdict.

## E. Table 3 (secondary, scored separately; height chosen POST HOC): E(m, 12, 2, 200, B, U), m = 3..16

PASS for a row iff K1-K7, G1, D0, D1, R0, L1, L2, L3 pass and P lies in [P_m - 1e-7, P_m + 1e-7]. A FAIL in table 3 does not touch tables 1 and 2.

| m | P_m | Bud | T | float e_L | float cval at Bud |
|---|---|---|---|---|---|
| 3 | 1.8805051 | 0.06 | 0.47141 | 0.0452 | 0.47140206 |
| 4 | 2.4259915 | 0.08 | 0.46228 | 0.0613 | 0.46227718 |
| 5 | 3.5542106 | 0.10 | 0.44447 | 0.0720 | 0.44446781 |
| 6 | 4.3344767 | 0.12 | 0.43325 | 0.0890 | 0.43324449 |
| 7 | 5.5118438 | 0.14 | 0.41750 | 0.1023 | 0.41749819 |
| 8 | 6.3258660 | 0.17 | 0.40765 | 0.1238 | 0.40764164 |
| 9 | 7.6903633 | 0.18 | 0.39195 | 0.1367 | 0.39194815 |
| 10 | 8.6816473 | 0.21 | 0.38172 | 0.1590 | 0.38171301 |
| 11 | 10.0496976 | 0.23 | 0.36846 | 0.1757 | 0.36845297 |
| 12 | 11.0376711 | 0.27 | 0.35981 | 0.2042 | 0.35980546 |
| 13 | 12.5621054 | 0.29 | 0.34709 | 0.2201 | 0.34708606 |
| 14 | 13.7014139 | 0.33 | 0.33849 | 0.2497 | 0.33848371 |
| 15 | 15.2072362 | 0.36 | 0.32775 | 0.2710 | 0.32774175 |
| 16 | 16.3240631 | 0.41 | 0.32050 | 0.3092 | 0.32049231 |
(S0max float 0.053 to 0.250; e_R 2e-18 to 3e-31; here c = 9/2, so R0 matters more than at height 17.)

## F. Exact side checks used in the proof text

F.1 psi(15/2) > log 2pi.   F.2 for each scored (m, eta0): 2h (1 - UP(p1)/4) >= 1/h.   F.3 n_C pi/2 + n_R pi/4 = (m+1) pi/4 (exact, both parities).   F.4 17^2 >= 5 and 12^2 >= 5.   F.5 eta0 >= h for eta0 = 17 and 12 (used in [LS] (5a)).

## G. What a FAIL means

- A.0, A.1, A.2a, A.3, A.4, A.5, A.6 FAIL: the instrument is not trusted; nothing else is scored. (A.0 FAIL on m = 1..8 means the Gamma data or the sign rule is wrong; a null that does not fail means the control cannot see a wrong Gamma factor.)
- A.2b FAIL: recorded as a FAILED prediction; the tables are unaffected.
- A B item not behaving as stated: INSTRUMENT FAIL. Report; the design seat must explain before any table is scored. If B.1 does not fail at m = 10, the central claim of DESIGN-SYMM-v2 section 4.2 is wrong.
- K FAIL: a constant in [LS] is wrong for that case; stop that case and return it to the proof seat.
- C, D, E FAIL with canaries matched: the cell rounding or method U ate the margin; report the worst cell. **No budget, threshold, block, tail parameter, grid, node set or method assignment may be changed after seeing results; a new choice is a new sealed run.**
- Not computed here and not certified: automorphy and the analytic inputs (gate); the true pull (computing seat, floats).

## H. POST HOC disclosure (to be copied into the bar before sealing)

All of the following float material existed, and was seen by the design seat or the lead, before this spec was written. Budgets, thresholds, blocks, the tail parameters, the height 12 of table 3 and the method assignment were all chosen with these floats in view. The sealed run tests whether certified arithmetic confirms them; it is not a blind prediction of the float values.
1. proof/scratch/ (this seat): design.py, design_v1.py, big.py, brk.py, tier2.py, final.py, final2.py, final3.py, chk.py, truth.py, env.py, arbtime.py, uprobe.py, uprobe2.py, thetaprobe.py, blockS.py, tailchk.py, a5probe.py (round 3: float U/Q ratios per integral; the A.5 bands were set from it), patch.py, patch2.py, mk_*.py, fix*.py and their outputs
   table17.out, optB.out, brk.out, final.out, final2.out, final3.out, truth.out, thetaprobe.out. (arbtime.py and uprobe.py run Arb for timing only; arbtime.py prints two unscored integrals; thetaprobe.py computes the A.0 ratio in floats for m = 7, 8, and the A.0 truncations were fixed from it; blockS.py evaluates the block-S closed forms of section 5 in floats: never binding, e.g. S0_S = 0.759 and ED_S = 2.91 at m = 280 against 0.894 and 9.81 on the cells.)
2. seats/compute/ (computing seat): REPORT.md, table.md (Arb values of P_m for m <= 16, quoted in A.4), and its logs and JSON files.
3. referee/scratchA/ (refA_tables, refA_saddle, refA_pubB) and referee/scratchB/ (refB_float.py, out124.txt, out3.txt, repsi1.py): independent float recomputations of the thresholds of tables 1 to 3, of the break degrees and of Re psi'.
4. gate/src/symm_sign.py, symm_sign2.py and rootnumber_check_*.out: the float theta-symmetry values quoted in A.0.
5. **The eta0 = 12 table (E) is POST HOC twice over:** the height was picked after a float scan of heights (optB.out).
6. referee/scratchC/ and referee/scratchD/ (referees C and D: independent floats of e_D(tau), of every threshold, of K2, A.0, A.5, A.6 and timings).
7. **The outputs of arbtime.py, uprobe.py and uprobe2.py were not saved;** their numbers in this file and in SPEEDUP-SYMM.md are as read off the terminal by this seat, and referee D's refD_arbtime16.out is the only saved timing file. The DEV probes of section M replace them as the timing basis.
8. The float canaries in this file. Every "float" or "canary" number above is from these files.

## I. Pins and instrument file names

Inputs to pin by sha256 in the bar (values at the time of writing):
  uni/cc/CC-SPEC-sealed.md 40a43c57a8f382aa38c6aed2fb04f94c35c17efecd72291ed4c9c03dced51c8f;  uni/proof/allk/CC-SPEC-ALLK.md b272b575ce8de31dc4164bd3483e93e9d56b66b6f3b9d0b480e89d2b63e5b7a6;
  symm/seats/compute/table.md 9edc674e789779549232284a38e9cf71551b80f8607680cdd4dcd09dbe7f17b3;  this file and proof/LEMMA-L-SYMM-v3.md (hashes to be taken by the lead at sealing, after the referee pass on [LS] section 4 and section 9).
  For reference only (not imported): gate/src/symm_sign.py 6ee01434fe8e93b9195fd379e1404f46352d3a5f491e7b1c9aaaadc48615d407; symm_sign2.py 4da8692a0ed909009e053cb413f66267d483bf85fbfd8ca61ed7294adfe9e60c.
Instrument files to be written after sealing and pinned before the first scored run (directory symm/cc/):
  symm_engine.py (sections 1-6, both routes, both methods, gamma_data);  symm_theta.py (A.0);  symm_controls.py (A.1-A.6, B.1-B.7);  symm_tables.py (C, D, E drivers, D.0 coverage);  verdict_symm.py (reads the JSON files, applies every check of section K, prints one verdict line per item);
  run_symm.sh (the run order of section J; **parse-checked by executing it with a --dry flag that runs every command line on a trivial case, and by bash -n, before pinning**);  bar-symm.md (with the `## Seal fields` block of the sealed-test skill, every field filled or `none - <why>`: formula_ref, calibrated_on, depends_on, null_not_symmetry, target_form, parameters, instruments, tolerances, ceiling, toy_model; and a "tricks checked" line from `lab.py tricks --file`, since the run exceeds 10 minutes);  proof/SPEEDUP-SYMM.md (cited in the bar);  cc-spec-symm-sealed.md (a byte copy of this file);  symm_sha256.txt (all of the above).
The verdict script must be written and pinned before any scored run and must contain every threshold of section K as a literal.

## J. Run order, runtime projection, process limit

**At most 2 engine processes at a time** (lab limit), each under memcap 8, one line of progress per finished run, a watcher armed. The full reasoning, the lever taken and the alternatives are in proof/SPEEDUP-SYMM.md, which must be cited in the bar.
Timing basis: referee D's saved refD_arbtime16.out (Q at m = 16: 0.04 to 0.12 s per integral, 10 to 20 min per full run; U: 7.1 microseconds per interval, 0.18 s per cell for a 20000-term sum) and this seat's unsaved probes (H.7). The DEV probes of section M give the binding numbers.
| run class (scored) | count | each | sequential total |
|---|---|---|---|
| A.0 theta control, m = 1..8 and four nulls, truncation 1600 (float, mpmath) | 12 cases | 0 to 10 min | 30 to 75 min |
| A.1 sealed instrument at (12, 1) | 1 | - | 5 to 15 min |
| method Q: A.2a/A.2b, A.3 (m = 1); A.5(a) Q side at m = 16; A.5(b) Q rows; B.1 at m = 7, 9, 10 (full runs, L.1) | 7 | 1 to 25 min | 23 to 55 min |
| method U, (2, 200): table 1 (16), table 3 (14), 3 envelopes of [17, 32], D.2 at 17, B.5, B.7 planted, A.5 U side | 37 | 0.5 to 2 min | 19 to 57 min |
| method U, (4, 20000): 18 envelopes, 6 for D.2, B.2 | 25 | 1.5 to 3.5 min | 38 to 88 min |
| per-degree arithmetic for 264 degrees; A.4, A.6, B.3, B.4, B.6, D.0, D.1, D.3, D.4, F | - | - | 5 to 15 min |
**Projection for the scored plan: 120 to 305 minutes of work, i.e. 1.0 to 2.5 hours of wall time on 2 processes (centre about 1.7 h). The upper end is above 2 hours.** The range is wide because no engine exists yet; the DEV probes (M) narrow it before the seal.
If the DEV timings project more than 2 hours of wall time, the bar says so with the range, and the run needs the owner's go before it starts (doctrine #33). It is not a mid-run stop.
Not scored, run only after the verdict is printed, as a separate job (16 to 43 min sequential): route A at m = 8; route B at m = 300..306; the stretch block (299, 300, 298).
Mid-run guard: every run prints the time of its first three cells; if any single run projects above 25 minutes, the build seat stops before the next run and reports. Allowed then: nothing that changes a scored quantity (no change to nodes, cells, tolerances, parameters, thresholds, formulas or method assignment); only scheduling.
Order (two streams): stream 1: A.0 (m = 1..8, then the nulls). Stream 2: A.6, A.4, D.0, F; A.1; A.2a/A.2b, A.3; B.3, B.4; A.5; B.1; then table 1 (then B.5, B.6, D.1, D.3, C.max). When stream 1 is done it takes table 3 and the [17, 32] block; stream 2 takes the (4, 20000) runs, D.2, B.7, B.2; then per-degree arithmetic and the staircase.
A scored table is not given a HOLD before A.0 has finished and passed, whatever the order of completion.

## K. Complete list of scored items and thresholds

| item | PASS condition |
|---|---|
| A.0 | m = 1..8 at truncation 1600 (underflow rule), y in {1.1, 1.3, 1.7}: abs(R - eps_m) <= 5e-3; nulls N1-N4 (N4: M = {6, 7, 33/2, 35/2}): max_y abs(R - 1) > 0.05 and max_y abs(R + 1) > 0.05 |
| A.1 | sealed instrument passes; UP(c(12, 1)) in [0.49200766, 0.49200767] |
| A.2a | P in [0.80139265, 0.80139266]; UP(e_L) <= 0.01; UP(cval) in [0.49200766, 0.49200767] |
| A.2b (separate prediction) | UP(e_G) <= 0.0034368; UP(e_D) <= 0.0032346; UP(e_R) <= 1e-20 |
| A.3 | route A, m = 1: G1, D0, D1, L1 (0.01), L2 pass; UP(cval) in [0.49200766, 0.49200767] |
| A.4 | m = 1..16: UP(abs(P - Pref_m)) <= 1e-16 (16 values printed in A.4) |
| A.5 | (a) m = 16, every cell: LO(EG^Q) <= UP(EG^U) <= 1.10 UP(EG^Q); LO(ED^Q) <= UP(ED^U) <= 1.02 UP(ED^Q). (b) m = 14, 15, 16 on (2, 200) and m = 33 on (4, 20000), cells 0, 192, 383: 16 near rows LO(Q) <= UP(U) <= 1.10 UP(Q); 8 far rows LO(Q) <= UP(U) <= 250 UP(Q) |
| A.6 | 3840 cells on [0, 60]: LO(Re psi'(3/4 + it)) > 0; 1/36 > 0; null at abscissa 1/4 fails |
| B.1 | route A: m = 10: UP(Glow - e0) < 0 in cell 383; m = 9: in cell 383 either UP(Glow - e0) < 0, or LO(Glow - e0) > 0 and LO(S0) > 1; m = 7 with Bud 0.75: G1, D1, L1, L2 pass |
| B.2 | m = 320: K-checks pass; LO(S0) > 1 in cell 383 (m = 300..306 descriptive, not scored) |
| B.3 | (a) K1 fails; (b) K1 bypassed, Bud 0: G0 in [-0.0592, -0.0590] |
| B.4 | m = 2, nu forced 0: P outside [1.31334081, 1.31334082] |
| B.5 | d_2 planted at m = 12 (method U): UP(e_D) < 0.0175; correct table-1 run: LO(e_D) >= 0.0175 |
| B.6 | correct run at m = 12: theta_12 in [10.21017612, 10.21017613] and LO(Th) >= 10.21 in cell 383; with theta_m forced 0: UP(Th) < 10.21 |
| B.7 | E(64, 17, 2, 200, B, U): LO(S0) > 0.5 in cell 383; E(64, 17, 4, 20000, B, U): UP(S0max) < 0.2 |
| C rows m = 1..16 | K1-K7, G1, D0, D1, R0 (1e-9), L1 (Bud), L2, L3 (T) and the P window, with (Bud, T) = (0.01, 0.49201), (0.01, 0.48494), (0.01, 0.47352), (0.02, 0.46553), (0.02, 0.45271), (0.02, 0.44332), (0.02, 0.43135), (0.03, 0.42267), (0.03, 0.41067), (0.03, 0.40169), (0.03, 0.39095), (0.04, 0.38296), (0.04, 0.37255), (0.04, 0.36460), (0.04, 0.35537), (0.04, 0.34831) |
| C.max | maximum at m = 1, below 0.49201; strictly decreasing in m |
| D.0 | coverage of 17..280 by the 21 (block, class) pairs |
| D blocks | per block and class: K-checks, G1, D0, D1 at m_K; per degree: K1, R0, L1 with Bud = 0.10, 0.20, 0.40, 1.0, 1.8, 6.0, 20 for blocks ending at 32, 64, 100, 160, 200, 250, 280; L2 |
| D named degrees | UP(cval_m) < T for (m, T) = (17, 0.33978), (32, 0.25265), (33, 0.24812), (64, 0.16222), (65, 0.16044), (100, 0.11607), (101, 0.11533), (160, 0.07920), (161, 0.07889), (200, 0.06555), (201, 0.06571), (250, 0.05423), (251, 0.05504), (280, 0.04984) |
| D staircase | max UP(cval_m) over [17, 280] < 0.33978; [32, 280] < 0.25265; [64, 280] < 0.16222; [100, 280] < 0.11607; [160, 280] < 0.07920; [201, 280] < 0.06571 |
| D.1, D.2, D.3, D.4 | as stated in section D |
| E rows m = 3..16 (scored separately) | as C with eta0 = 12 and (Bud, T) = (0.06, 0.47141), (0.08, 0.46228), (0.10, 0.44447), (0.12, 0.43325), (0.14, 0.41750), (0.17, 0.40765), (0.18, 0.39195), (0.21, 0.38172), (0.23, 0.36846), (0.27, 0.35981), (0.29, 0.34709), (0.33, 0.33849), (0.36, 0.32775), (0.41, 0.32050) |
| F.1-F.5 | exact checks as stated |
Not scored: route A at m = 8; m = 300..306 on route B; the stretch block [281, 300]; cval at the measured e_L; every canary.
Verdict lines: HOLD for table 1 (with C.max), table 2 (with D.0-D.4 and the staircase) and table 3 are given separately, each requiring all of A (except A.2b) and all of B to behave as stated.


## L. Driver and verdict semantics (binding on the build seat)

L.1 **Per-cell recording.** A failure of G1 or D1 in a cell is recorded for that cell (with the balls that decided it) and the run continues through cell 383 and block S. Quantities that are undefined after a failed check in a cell (EG after a failed G1; ED, gA, ER after a failed D1) are recorded as null for that cell. A run-level check passes only if it passes in every cell. (B.1 at m = 10 fails G1 in many cells before the scored cell 383.)
L.2 **Per-item exception capture.** The driver catches every exception per item (per run, per cell, per A.0 case), records the traceback under that item and goes on to the next item. An item with an exception has no PASS.
L.3 **Planted-error flag.** Every planted or forced variant (B.3(b), B.4, B.5, B.6, B.7, the nulls N1-N4, the A.6 null, D.3) is produced by a named flag of the engine, written into the JSON of that run. The verdict script refuses to score a table row from a JSON that carries any plant flag. Demo before pinning: one run with the B.4 flag, showing the flag in the JSON and the refusal.
L.4 **A must-fail that crashes is VOID, not a FAIL-as-expected.** A must-fail item counts only if the run completed without exception and the stated certified inequality holds (for example LO(S0) > 1). VOID items are INSTRUMENT FAIL.
L.5 **JSON fields per run:** the inputs (m, eta0, x_c, N0, route, method, plant flags); the Gamma data; P, p1, omc, om1c, K_S, K1_S, c1, theta_m; each K-check with its two sides; per cell and for block S: tl, th, bm, Glow, e0, e1, h0, h1, EG, main0, main1, tail0, tail1, S0, S1, ED, gA, Th, JH(0), JH(1), JF(0), JF(1), Ea1, Ea2, Eb, ER, and the status of G1, D0, D1; T_c, TL_c with radii; the outputs of section 6; cval, G0; times of the first three cells and of the run; versions (python-flint, mpmath) and the sha256 of the instrument files.
  A.0: per (case, y): R at 800 and at 1600, both theta values, and the stop index of each side (or "none"). A.5(b): per row both balls and the ratio. Every ball as (midpoint, radius) in decimal with at least 30 digits.
L.6 **Radius rule** (section 0) is applied by the verdict script to every scored ball, not only by the engine.
L.7 The verdict script prints, per item of section K, PASS / FAIL / VOID with the numbers compared, then the three verdict lines. It contains every threshold as a literal and reads no working file.

## M. Pre-seal checklist: DEV probes on the frozen engine (unscored, labelled DEV, outputs saved under symm/cc/dev/, listed in the bar)

All at parameters on the hard side of, and outside, the scored set. Any failure here is fixed BEFORE sealing (the spec is then re-issued); nothing here may be repeated at scored parameters before the seal.
| DEV | run | what must be seen |
|---|---|---|
| (i) | E(300, 17, 4, 20000, B, U), E(299, ...), E(298, ...) | K1-K7, D0 (after the precision raise), G1, D1, R0, block S, the radius rule; time of the first three cells and of the whole run |
| (ii) | E(34, 17, 2, 200, B, U) (tail rule broken on purpose) | the hard side of (2, 200): same list |
| (iii) | E(17, 17, 2, 200, B, Q) and E(17, 12, 2, 200, B, U) | the hard side of method Q (beyond its scored use at m <= 16) and of table 3 at height 12: same list, and timing |
| (iv) | K-checks alone at m = 330 | that "K-checks pass" (needed by B.2 at m = 320) holds beyond 320 |
| (v) | symm_theta.py end to end, m = 1..8 at truncation 1600 | the underflow rule fires where expected (m = 1, 2) and nowhere it should not; timing per case |
| (vi) | the A.5(b) rows at m = 13 on (2, 200) and m = 34 on (4, 20000), cells 0, 192, 383 | every near ratio <= 1.08 and every far ratio <= 200 (headroom against the bands 1.10 and 250); if not, the bands are re-set and the spec re-issued before sealing |
| (vii) | driver demos | L.1 on a route-A run at m = 12 (G1 fails early, run reaches cell 383); L.3 plant-flag refusal; L.4 a forced exception in a must-fail gives VOID; run_symm.sh --dry and bash -n |
(i)-(v) are referee D's list; (vi) and (vii) are added by this seat. The wall-time projection of section J is recomputed from (i), (ii), (iii), (v) and written into the bar with a range.

## Lead amendment before seal (2026-12-17; part of this sealed spec, written before any scored run)
LA.1 (A.5(b) far rows, after the 03:37 scribe pass and the build seat's DEV_A5_far_plant.json): a far row counts only where LO(Q) > 0. A far row whose Q ball contains 0 is recorded VACUOUS and is never a pass. Each of the four A.5(b) runs must have at least 8 counted far rows; otherwise A.5(b) FAILS. Near rows are unchanged (band 1.10).
LA.2 (statuses): the verdict reports PASS, FAIL, REFUSED, MISSING, VOID and VACUOUS. A REFUSED or VACUOUS row is never counted as a pass or as a FAIL. An item that depends on such rows inherits that status, and a table line FAILs only when some item FAILs.
LA.3 (exposure): the DEV probe of B.7 at m = 64 also computed the scored envelope run for block [33,64], class 0 mod 4, and the per-degree values cval_64 = 0.16221032, cval_62 = 0.1658578 and cval_60 = 0.1697916 were seen before sealing. These are disclosed as POST HOC exposure. The thresholds were fixed in CC-SPEC-SYMM-v3 before that probe and are not changed.
LA.4 (headroom accepted by the lead): the A.5 near band has 1.9x headroom over the measured inflation (1.0528 against 1.10). The lead accepts this below the 2x rule because the band was fixed by referee D before any U/Q measurement. A.0 runtime is about 1.8-2.0 h (spec said 30-75 min), within the owner's go of 12-17.
