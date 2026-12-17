# LEMMA-L-SYMM v3: the pull at height eta0 for L(s, Sym^m Delta), every constant explicit (design and proof seat, round 3, 2026-12-17)

**v3 (v2 kept as LEMMA-L-SYMM-v2.md).** Referee C (referee/REFEREE-C.md) read the section-4 tail, section 9 and (5a): nothing BROKEN, two HOLDS WITH FIX. Referee D (REFEREE-D.md) asked for one lemma line. Changes from v2, all text:
(i) (1.5): the bound for X >= 50 restated (D item 5); (ii) section 4: "e_G(tau)" wording (C 1(c)); the sentence on unchanged floats corrected (C 1(b)); the tail-float sentence corrected (C 1(a): the v2 numbers were tau = 1/128 values);
(iii) section 9: the (up) step is now proved by referee C's psi'/Poisson argument instead of an uncited Stirling bound (C 2). No formula used by the CC changes.

**v2 (v1 kept as LEMMA-L-SYMM.md).** Applies referee A (referee/REFEREE-A.md: six items, nothing BROKEN in section 2; two HOLDS WITH FIX) and referee B (referee/REFEREE-B.md: nothing BROKEN; (5a) gap, Z' to be written out, envelope rules), the gate (gate/PRIOR-ART-SYMM.md) and the scribe notes.
Changes: (1.2') added with proof; (1.3) one switch point m >= 33; (1.6) added; (2a) wording; (2b) growth sources; **section 4 tail rewritten** (see the note there: a defect of v1 that neither referee listed, found by this seat while fixing block S);
(5a) rewritten (both referees' repairs combined, reasons stated); section 6 sentence corrected and a both-signs paragraph added; section 7 envelope rules added; section 9 (Proposition Z' at degree d, in full) is new.
The new tail of section 4 and section 9 are unrefereed. No number is certified. Floats: proof/scratch/final3.out (v2 formulas), referee/scratchA, referee/scratchB.


Base text: [P] = uni/release/PROOF-ALLWEIGHT.md section 7 and [L4] = uni/proof/LEMMA-L-v4.md. This file is self-contained for the parts that change
(sections 2, 4, 5 are new proofs; section 3 is [L4] section 4 with the phase removed). Unrefereed. No number in this file is certified; the constants are to be certified by CC-SPEC-SYMM.

## 1. Setting and constants

m >= 1, d := m + 1. Shifts mu_j := 11 j/2 for j in J_m := {m, m-2, ...} with j >= 1; n_C := |J_m| = ceil(m/2). For m even: nu := (m/2) mod 2, n_R := 1; for m odd n_R := 0.
G(s) := prod_{j in J_m} Gamma_C(s + mu_j) * [m even] Gamma_R(s + nu),  Gamma_C(s) = 2 (2 pi)^{-s} Gamma(s),  Gamma_R(s) = pi^{-s/2} Gamma(s/2).
Lambda(s) := G(s) L(s), L(s) = sum lambda(n) n^{-s}, lambda(n) real, |lambda(n)| <= d_d(n) (the d-fold divisor function, d_d(p^a) = binom(a + d - 1, d - 1)), Lambda entire, Lambda(s) = eps Lambda(1 - s), |eps| = 1,
Lambda(conj s) = conj Lambda(s), |Lambda| <= B_Lambda < inf on -1/2 <= Re s <= 3/2 (DESIGN-SYMM (I3')).
Lambda_tau(s) := (pi tau)^{-1/2} int_R e^{-r^2/tau} Lambda(s + r) dr; Lambda_tau'(s) = (2/tau)(pi tau)^{-1/2} int_R r e^{-r^2/tau} Lambda(s + r) dr; 2 L_eta0(tau, 2T) = Re (Lambda_tau'/Lambda_tau)(sigma1 + iT) ([P] (3.3)).

**(1.1) Real functions on x > 0.** g := log G,
  g(x) = sum_j [log 2 - (x + mu_j) log 2 pi + lgamma(x + mu_j)] + n_R [-(x + nu)/2 * log pi + lgamma((x + nu)/2)],
  g1(x) := g'(x) = sum_j [psi(x + mu_j) - log 2 pi] + n_R (1/2)[psi((x + nu)/2) - log pi],
  g2(x) := g''(x) = sum_j psi'(x + mu_j) + n_R (1/4) psi'((x + nu)/2) > 0,
  q2(x) := -g'''(x) = sum_j |psi''(x + mu_j)| + n_R (1/8)|psi''((x + nu)/2)| > 0.
g1 is increasing, g2 and q2 are decreasing, g is convex.
**(1.2) Complex bounds.** For Re z = x > 0 and every factor: Re psi(z) >= psi(x) (Re psi(x + iT) - psi(x) = sum_{n>=0} T^2/((n + x)((n + x)^2 + T^2)) >= 0, and this difference is nonincreasing in x);
|psi'(z)| <= psi'(x); |psi''(z)| <= |psi''(x)| (termwise). Hence, with G'/G, (G'/G)', (G'/G)'' the complex derivatives of log G:
  Re (G'/G)(x + iT) >= g1(x);  |(G'/G)'(x + iT)| <= g2(x);  |(G'/G)''(x + iT)| <= q2(x);  |Im (G'/G)(x + iT)| <= theta_m := d pi/4 for x >= 2
(|Im psi(z)| < pi/2 for Re z >= 1; the Gamma_R term carries the factor 1/2 and has real part of its argument >= 1 when x >= 2; n_C pi/2 + n_R pi/4 = d pi/4).
**(1.2') Re psi'(z) > 0 for Re z = x >= 3/4** (referee A's lemma). psi'(z) = int_0^inf t e^{-zt}/(1 - e^{-t}) dt, and t/(1 - e^{-t}) = 1 + t/2 + K(t), K(t) := (t/2) coth(t/2) - 1 = sum_{k>=1} 2 t^2/(t^2 + 4 pi^2 k^2).
Each term has second derivative 4 a^2 (a^2 - 3 t^2)/(t^2 + a^2)^3 (a = 2 pi k), of modulus <= 4/a^2 (|1 - 3u| <= (1 + u)^3 for u >= 0), so |K''| <= sum_k 1/(pi^2 k^2) = 1/6; K(0) = K'(0) = 0 and K grows linearly.
Two integrations by parts: psi'(z) = 1/z + 1/(2 z^2) + z^{-2} int_0^inf K''(t) e^{-zt} dt. Re(1/z) = x/|z|^2, Re(1/(2 z^2)) >= -1/(2|z|^2), |int K'' e^{-zt}| <= 1/(6x). Hence **Re psi'(z) >= (x - 1/2 - 1/(6x))/|z|^2 > 0 for x >= 3/4** (at x = 3/4: 3/4 - 1/2 - 2/9 = 1/36). QED
Consequence: **Re (G'/G)(u + iT) is nondecreasing in u for u >= 3/2** (Gamma_C arguments have real part >= 7, the Gamma_R argument >= 3/4). The lemma is sharp in spirit: Re psi'(x + iT) is negative for small x (referee B, FLOAT: min over T of Re psi'(1/4 + iT) = -1.03). At x = 3/4 it stays positive and decays like (1/4)/T^2 (referee A, FLOAT: 6.94e-5 at T = 60, the smallest value on [0, 60]).
In this file (1.2') is used only for u >= sigma1 (arguments >= 9/2), see (5a); the edge value 3/4 is not load-bearing.
**(1.3) Parameters.** eta0 > sqrt 5; sigma1 := (1 + eta0)/2; cut abscissa x_c in {2, 4}; c := sigma1 - x_c > 0; h := sigma1 + 1/2; xm := max(7/2, x_c); N0 a positive integer. Standing requirements, all checked by the CC:
  sigma1 >= max(7/2, x_c) + 1;  P := g1(sigma1) > 0;  (sigma1 - max(7/2, x_c)) P >= 1;  p1 := g2(sigma1) < 2.
Published values: eta0 = 17, sigma1 = 9, x_c = 2, c = 7, h = 19/2. **Tail parameters (one rule, the same in CC-SPEC-SYMM-v3): (x_c, N0) = (2, 200) for m <= 32; (4, 20000) for m >= 33.**
**(1.4) Taylor remainders (closed forms; all are >= 0 because g''' < 0).**
  omega_+(rho) := g(sigma1) + rho g1(sigma1) + (rho^2/2) g2(sigma1) - g(sigma1 + rho),  rho >= 0;   omega_+(rho) <= min(q2(sigma1) rho^3/6, p1 rho^2/2).
  omega_-(t) := g(sigma1 - t) - g(sigma1) + t g1(sigma1) - (t^2/2) g2(sigma1),  0 <= t <= c;   omega_c := omega_-(c).
  omega_far(t) := g(x_c) - g(x_c + t) + t g1(x_c + t) - (t^2/2) g2(x_c + t),  t >= c;   omega_far(c) = omega_c;  omega_far(t) = int_0^t (v^2/2) q2(x_c + v) dv.
  omega(rho) := omega_+(rho) for rho >= 0; omega_-(|rho|) for -c <= rho < 0; omega_far(|rho|) for rho < -c.
(omega_+ = int_0^rho ((rho - u)^2/2) q2(sigma1 + u) du; the bound p1 rho^2/2 follows from omega_+ = int_0^rho (rho - u)(g2(sigma1) - g2(sigma1 + u)) du. This replaces the published 0.079 rho^2; at m = 1 it is 0.036 rho^2.)
**(1.5) Far growth, uniform in m.** For y > 1: |psi''(y)| <= 1/((y - 1) y) (2/(y + n)^3 <= 1/((y+n-1)(y+n)) - 1/((y+n)(y+n+1)), telescoping). The shifts are spaced by 11 and mu_min >= 11/2, so for x >= 2:
  sum_j |psi''(x + mu_j)| <= 1/((x + 9/2)(x + 11/2)) + 1/(11 (x + 9/2)).
For X >= 50: X^2 |psi''(X)| <= X/(X - 1) <= 1 + 2/X <= 1.04 (first line of (1.5)); on [1, 50] the CC check K2 gives <= 2.41 (cells of width 1/4096 on [1, 2], 1/64 on [2, 50]). So sup_{X >= 1} X^2 |psi''(X)| <= 2.41, and the Gamma_R term satisfies (v^2/16)|psi''((x_c + nu + v)/2)| <= 0.61. Hence (v^2/2) q2(x_c + v) <= 1/2 + v/22 + 0.61 n_R and
  **omega_far(t) <= omega_c + a_far (t - c) + (t^2 - c^2)/44,  a_far := 1/2 + 0.61 n_R,  for all t >= c and all m.**
**(1.6) First-order remainders (closed forms, all >= 0 and nondecreasing; the first two are the derivatives of omega_+ and omega_-, the third is the first-order analogue of omega_far).**
  omega1_+(rho) := rho g2(sigma1) - (g1(sigma1 + rho) - g1(sigma1)) = int_0^rho (rho - u) q2(sigma1 + u) du <= p1 rho,  rho >= 0;
  omega1_-(t) := g1(sigma1) - t g2(sigma1) - g1(sigma1 - t) = int_0^t (t - u) q2(sigma1 - u) du,  0 <= t <= c (convex in t, so omega1_-(t) <= (omega1_c/c) t, omega1_c := omega1_-(c));
  omega1_far(t) := g1(x_c + t) - g1(x_c) - t g2(x_c + t) = int_0^t v q2(x_c + v) dv,  t >= c;  omega1_far(c) = omega1_c;  omega1_far(t) <= omega1_c + (2 a_far/c + 1/11)(t - c) by (1.5).
  omega1(rho) := omega1_+(rho), omega1_-(|rho|), omega1_far(|rho|) on the three ranges. With R3 of (2c): |R3'(rho)| <= omega1(rho) (R3'(rho) = int_0^rho (rho - u)(G'/G)''(w0 + u) du; same real-part bounds as for omega).
  **K1_S := max(p1, omega1_c/c, 2 a_far/c + 1/11)**, so that omega1(rho) <= K1_S |rho| for every real rho.
Every omega and omega1 is monotone in |rho| on each range (derivatives omega1 >= 0, and g2(sigma1) - g2(sigma1 + rho) >= 0, g2(sigma1 - t) - g2(sigma1) >= 0, t q2 >= 0). The CC's upper-sum method (CC-SPEC-SYMM-v3 1.6, used for m >= 17) rests on this: for W nonnegative nondecreasing and a concave exponent, int_a^b x^j e^{E(x)} W(x) dx <= (b - a) b^j e^{max E} W(b).


## 2. The complex saddle. PROVED-HERE

Fix T real and tau in (0, 1/2], s := sigma1 + iT. Assume P > 0 and p1 < 2.
**(2a) Existence.** Let Hbar := {rc : Re rc >= 0} and Psi(rc) := (tau/2)(G'/G)(s + rc). On Hbar every Gamma argument has real part >= sigma1 (the Gamma_R argument has real part >= (sigma1 + nu)/2 >= 9/2 at eta0 = 17). For rc in Hbar: Re Psi(rc) >= (tau/2) g1(sigma1 + Re rc) >= (tau/2) P > 0 by (1.2), so Psi maps Hbar into itself;
|Psi'(rc)| <= (tau/2) g2(sigma1) = tau p1/2 <= p1/4 < 1 on the convex set Hbar, so Psi is a contraction. There is a unique rc = r0 + i y in Hbar with
  **2 rc/tau = (G'/G)(s + rc) =: Lc,   Lam0 := Re Lc = 2 r0/tau,   theta := Im Lc = 2 y/tau.**
w0 := s + rc = sigma1 + r0 + i T', T' := T + y. Then r0 > 0, **Lam0 >= g1(sigma1 + r0) >= P**, |theta| <= theta_m, |y| <= tau theta_m/2.
With Lam1 := Re (G'/G)(sigma1 + iT'): Lam0 <= Lam1 + r0 p1 = Lam1 + tau p1 Lam0/2, so **(2.1) Lam0 <= Lam1/(1 - tau p1/2) <= Lam1/(1 - p1/4), and Lam1 >= P.**
**(2b) Contour shift.** r -> e^{-r^2/tau} Lambda(s + r) is entire, and for |Im r| <= |y| it is O(exp(-(Re r)^2/tau + C |Re r| log(2 + |Re r|))) (for Re r -> +inf by |L| <= zeta(2)^d and Stirling; for Re r -> -inf by the functional equation and the same bound, or simply because Lambda has finite order: input 3, Godement-Jacquet, CITED). By Cauchy's theorem
  Lambda_tau(s) = (pi tau)^{-1/2} int_R e^{-(r + iy)^2/tau} Lambda(s + r + iy) dr,   Lambda_tau'(s) = (2/tau)(pi tau)^{-1/2} int_R (r + iy) e^{-(r + iy)^2/tau} Lambda(s + r + iy) dr.
Put r + iy = rc + rho, rho := r - r0 real. The argument of Lambda is w0 + rho, with real part sigma1 + r0 + rho and imaginary part T'.
**(2c) Expansion.** For rho >= -c - r0 (real part of w0 + rho at least x_c):
  e^{-(rc + rho)^2/tau} G(w0 + rho) = C0 exp(-beta rho^2 + R3(rho)),   C0 := e^{-rc^2/tau} G(w0),   beta := 1/tau - (G'/G)'(w0)/2,
  R3(rho) := int_0^rho ((rho - u)^2/2)(G'/G)''(w0 + u) du.
(The linear terms -2 rc rho/tau and Lc rho cancel by the saddle equation. This is the whole point: no phase e^{i theta rho} remains.)
b := Re beta. By (1.2): **1/tau - p1/2 <= b <= |beta| <= 1/tau + p1/2.**  |R3(rho)| <= omega(rho): for rho >= 0, Re(w0 + u) >= sigma1 + u; for -c <= rho < 0, Re(w0 + u) >= sigma1 - |u|;
for -c - r0 <= rho < -c, Re(w0 + u) >= sigma1 + r0 - |u| >= x_c + |rho| - |u|; in each case q2 is decreasing and the integral is the closed form of (1.4).
**(2d) Size of C0.** |C0| = e^{y^2/tau} e^{-r0^2/tau} |G(sigma1 + r0 + iT')|, and e^{-r0^2/tau}|G(sigma1 + r0 + iT')|/|G(sigma1 + iT')| = exp(int_0^{r0} [-2u/tau + Re (G'/G)(sigma1 + u + iT')] du).
The integrand vanishes at u = r0 and its u-derivative is <= -2/tau + p1 < 0, so it is >= 0 on [0, r0]. Hence **|C0| >= e^{y^2/tau} |G(sigma1 + iT')|.**
**(2e) Moments.** For n >= 1, Ln := log n, j in {0, 1}:
  N_j(n) := int_{rho >= -c - r0} rho^j e^{-beta rho^2 + R3(rho)} n^{-rho} d rho;   G_j(n) := int_R rho^j e^{-beta rho^2} n^{-rho} d rho;
  G_0(n) = sqrt(pi/beta) e^{Ln^2/(4 beta)},   G_1(n) = -(Ln/(2 beta)) G_0(n);   in particular **G_1(1) = 0, |G_0(1)| = sqrt(pi/|beta|) >= Glow := sqrt(pi/(1/tau + p1/2))**;
  |G_0(n)/G_0(1)| = e^{Ln^2 Re(1/beta)/4} <= e^{Ln^2/(4b)}.
  eps_j(n; B) := int_{-c}^{inf} |rho|^j e^{-B rho^2}(e^{omega(rho)} - 1) n^{-rho} d rho + int_{-inf}^{-c} |rho|^j e^{-B rho^2 + omega(rho)} n^{-rho} d rho.
Then |N_j(n) - G_j(n)| <= eps_j(n; b) (as in [L4] (3d)); eps_j(n; b) <= n^{Ln/(2b)} eps_j(1; b/2) (Ln |rho| <= b rho^2/2 + Ln^2/(2b)); eps_j(B) := eps_j(1; B) is decreasing in B.
**(2f) Kept part.** A := (pi tau)^{-1/2} C0 sum_n lambda(n) n^{-s - rc} N_0(n),  B := (2/tau)(pi tau)^{-1/2} C0 sum_n lambda(n) n^{-s - rc} (rc N_0(n) + N_1(n))
(the Dirichlet series converges absolutely on the kept domain, real part >= x_c >= 2). |n^{-s - rc}| = n^{-sigma1 - r0}. Lambda_tau = A + Rem_0, Lambda_tau' = B + (2/tau) Rem_1,
  Rem_j := (pi tau)^{-1/2} int_{rho < -c - r0} (rc + rho)^j e^{-(rc + rho)^2/tau} Lambda(w0 + rho) d rho.

## 3. The Gamma part: e_G

M := (2/tau)(rc N_0(1) + N_1(1))/N_0(1) = Lc + (2/tau) <rho>, <rho> := N_1(1)/N_0(1). Since G_1(1) = 0: |<rho>| <= Dl := eps_1(b)/(Glow - eps_0(b)). Hence
  **Re M >= Lam0 - (2/tau) Dl >= P - e_G,   |M - Lc| <= e_G,   e_G := sup_{tau in (0, 1/2]} (2/tau) eps_1(b-)/(Glow - eps_0(b-)),   b- := 1/tau - p1/2.**
Requirement: Glow - eps_0(b-) > 0 on the whole range (CC check; FLOAT: (Glow - eps_0)/sqrt(pi tau) >= 0.93 for m <= 16, >= 0.88 for m <= 300).
Certification of the supremum, as in [L4] section 4: (i) tau in (0, 1/128]: on |rho| <= 1, omega <= c1 |rho|^3 with c1 := max(q2(sigma1)/6, omega_-(1)) (omega_-(t)/t^3 is nondecreasing; needs c >= 1), and e^y - 1 <= 2y for y <= 1 (needs c1 <= 1);
on |rho| > 1, omega(rho) <= K_S rho^2 with **K_S := max(p1/2, omega_c, omega_c/c^2 + a_far/c + 1/44)** (by (1.4), (1.5); needs c >= 1). So for b > K_S + 1:
  eps_0(b) <= 2 c1/b^2 + ts,  eps_1(b) <= 2 c1 Gamma(5/2)/b^{5/2} + ts,  ts := e^{-(b - K_S)}/(b - K_S).
(ii) tau in [1/128, 1/2]: the 384-cell geometric grid of the sealed weight-2 spec, each quantity at its unfavourable cell endpoint.
FLOAT (pointwise, eta0 = 17): e_G = 0.00067 (m = 1), 0.0012 (2), 0.0019 (12), 0.0020 (16), 0.0023 (64), 0.0026 (300). Bounded in m because q2 and omega_- near 0 are bounded in m ((1.5)).
Not in this version: the published terms m0 eps_0 and the factor e^{-pi^2/(16b)} in Glow. They came from the phase and are gone.

## 4. The Dirichlet part: e_D. PROVED-HERE

S0 := sum_{n>=2} lambda(n) n^{-s-rc} N_0(n)/N_0(1),  S1 := sum_{n>=2} lambda(n) n^{-s-rc} (N_1(n) - <rho> N_0(n))/N_0(1). Exactly: **B/A = M + (2/tau) S1/(1 + S0).**
kap0 := 1/(1 - eps_0(b)/Glow), so 1/|N_0(1)| <= kap0/Glow and |G_0(1)|/|N_0(1)| <= kap0.
**Terms 2 <= n <= N0.** N_1(n) - <rho> N_0(n) = -(Ln/(2 beta)) G_0(n) + (N_1 - G_1)(n) - <rho> G_0(n) - <rho>(N_0 - G_0)(n). With n^{-r0} <= 1, 1/(tau |beta|) <= den := 1/(1 - p1 tau/2), (2/tau) Dl(tau) <= e_G(tau) <= e_G (e_G(tau) := (2/tau) eps_1(b-)/(Glow - eps_0(b-)) at the same tau; the CC uses the per-tau value, which is valid and sharper),
gg(n) := e^{Ln^2/(4b)}, kk(n) := n^{Ln/(2b)} = e^{Ln^2/(2b)}, W := (2/tau) eps_1(b/2)/Glow, V := eps_0(b/2)/Glow:
  (2/tau)|term of S1| <= kap0 d_d(n) n^{-sigma1} [ den Ln gg(n) + W kk(n) + e_G (gg(n) + V kk(n)) ],   |term of S0| <= kap0 d_d(n) n^{-sigma1} [ gg(n) + V kk(n) ].
**Terms n > N0 (rewritten in v2; no divisor bound needed).**
*Why rewritten.* v1 bounded (2/tau)|N_1(n)| by (2/tau) int |rho| e^{-b rho^2 + omega} n^{-rho}. That integral is about 1/b, so the bound relative to Glow behaves like tau^{-1/2} T_c (N0 + 1)^{-c} and is unbounded as tau -> 0.
It was numerically invisible on [1/128, 1/2] (the two tail formulas agree within a factor 4 there, both far below the main sums), but the supremum over tau in (0, 1/2] did not exist. The fix keeps the cancellation by one integration by parts; the floats for tau >= 1/128 are unchanged at the digits printed in this file; at m = 280 e_D moves from 9.8113 to 9.8115 (the new tail is the larger one for tau >= 1/32: 4.0e-5 against 2.2e-5 at m = 280, tau = 1/2; referee C).
*Integration by parts.* With f(rho) := e^{R3(rho)} n^{-rho} and rho_b := -c - r0: N_1(n) = int_{rho_b}^inf rho e^{-beta rho^2} f d rho = e^{-beta rho_b^2} f(rho_b)/(2 beta) + (1/(2 beta)) int_{rho_b}^inf e^{-beta rho^2 + R3(rho)} n^{-rho} (R3'(rho) - Ln) d rho.
Since (2/tau)/(2|beta|) <= den, |n^{-sigma1 - r0 - rho_b}| = n^{-x_c} and |rho_b| >= c:
  (2/tau)|N_1(n)| n^{-sigma1 - r0} <= den [ int_{rho >= rho_b} e^{-b rho^2 + omega(rho)} n^{-sigma1 - r0 - rho} (omega1(rho) + Ln) d rho + n^{-x_c} Bd ],   **Bd := e^{-b c^2 + omega_c}**
(sup_{t >= c} e^{-b t^2 + omega(-t)} = e^{-b c^2 + omega_c} because by (1.5) the exponent decreases in t once 2 b c >= a_far + c/22, a CC check).
*Two-piece bound of the n-power.* For rho >= -c: n^{-sigma1 - r0 - rho} <= n^{-x_c} (N0 + 1)^{-(c + rho)} (n > N0, c + rho >= 0, r0 >= 0). For rho_b <= rho < -c: sigma1 + r0 + rho >= x_c, so the factor is <= n^{-x_c}.
*Sums.* T_c := sum_{n > N0} d_d(n) n^{-x_c} = zeta(x_c)^d - sum_{n <= N0} d_d(n) n^{-x_c};   TL_c := sum_{n > N0} d_d(n) Ln n^{-x_c} = d (-zeta'(x_c)) zeta(x_c)^{d-1} - sum_{n <= N0} d_d(n) Ln n^{-x_c}.
*Integrals.* I_0 := int_{-c}^{inf} e^{-b rho^2 + omega(rho)} (N0 + 1)^{-(c + rho)} d rho;  Iw := the same with the extra factor omega1(rho);  F_0 := int_{-inf}^{-c} e^{-b rho^2 + omega(rho)} d rho;  Fw := the same with omega1(rho).
  **tail of (2/tau)|S1| <= kap0 { den [ TL_c (I_0 + F_0) + T_c (Iw + Fw + Bd) ] + e_G T_c (I_0 + F_0) }/Glow;   tail of |S0| <= kap0 T_c (I_0 + F_0)/Glow.**
(The term with e_G is (2/tau)|<rho>||N_0(n)|, and |N_0(n)| n^{-sigma1 - r0} <= n^{-x_c}[(N0+1)^{-(c+rho)}-weighted integral + far integral].) FLOAT tails of S1 at tau = 1/128: 2e-24 (m = 33), 4e-21 (64), 9e-16 (160), 3e-11 (280); at tau = 1/2: 1.2e-18 (33), 2.7e-15 (64), 8.9e-10 (160), 4.0e-5 (280) (referee C for 64 and 280; the v2 sentence gave the tau = 1/128 values as tau = 1/2 values because the float routine did not track the tail in its maximum; fixed, scratch/final3b.out), all with (4, 20000); with (2, 200): 7e-16 (m = 1), 2e-10 (16), 1e-6 (32) at height 17, and 1e-4 at m = 16, height 12 (scratch/tailchk.py).
**The scored definition of e_D (the only one): e_D := sup_tau S1/(1 - S0), S1 := kap0 (main1 + tail1), S0 := kap0 (main0 + tail0),** main1, main0 the sums over 2 <= n <= N0 above; requirement S0 < 1 on the whole tau range. Then |A| >= |C0| g_A, g_A := (Glow - eps_0(b))(1 - S0)/sqrt(pi tau) > 0.
(The computing seat's 'leading-term' quantity, e.g. 71.08 at m = 300 against 96.19 here, has no kap0, no V, W and no tail; it is a float diagnostic and is not the quantity of the lemma.)
FLOAT (eta0 = 17): e_D = 0.00312 (m = 1; the published constant with a = 19/2 is 0.00323), 0.0225 (12), 0.153 (64), 0.741 (160), 9.81 (280), 96 (300); S0 = 0.0043, 0.028, 0.152, 0.429, 0.894, 0.988; S0 >= 1 from some m in 301..304 (1.007 at m = 304, pointwise at tau = 1/2).
**Block S (tau <= t := 1/128), closed forms.** kappa := 1 - p1/256, bS := 128 kappa, b' := b - K_S, kappa' := kappa - K_S/128 (requirement kappa' > 0 and bS/2 > K_S + 1). On all of R, e^{omega(rho)} <= e^{c1 + K_S rho^2} (c1 <= 1 covers |rho| <= 1; K_S the rest). With LN := log(N0 + 1) and LN |rho| <= b' rho^2/2 + LN^2/(2 b'):
  I_0/Glow <= IS0 := e^{c1} (N0+1)^{-c} e^{LN^2/(2 (bS - K_S))} sqrt(2/kappa')/gS;   Iw/Glow <= ISw := K1_S e^{c1} (N0+1)^{-c} e^{LN^2/(2 (bS - K_S))} 2 sqrt(t)/(kappa' sqrt(pi) gS);
  F_0/Glow <= FS0 := e^{-(bS - K_S) c^2}/(2 (bS - K_S) c sqrt(pi t) gS);   Fw/Glow <= FSw := K1_S e^{-(bS - K_S) c^2}/(2 (bS - K_S) sqrt(pi t) gS);   Bd/Glow <= BdS := e^{-(bS - K_S) c^2}/(sqrt(pi t) gS);   gS := (1 + p1/256)^{-1/2}.
Each right side bounds the left for every tau <= t (the first two are nondecreasing in tau through sqrt(tau) or constant; the last three contain tau^{-1/2} e^{-kappa' c^2/tau}, increasing on (0, t]). The main sums on block S are as in the sealed weight-2 spec with EPS replaced by the closed forms of section 3 (i) at B = b and B = b/2.

## 5. The remainder: e_R. PROVED-HERE

**(R1)** For 0 < x <= x' and real T: |G(x + iT)|/|G(x' + iT)| <= G(x)/G(x'). (log of the left side is -int_x^{x'} Re (G'/G)(u + iT) du <= -int_x^{x'} g1(u) du by (1.2). No integrality of x' - x is used; Gamma_R is covered.)
**(R2)** For 0 < x < sigma1 with (sigma1 - x) P >= 1 and real T: Lam1(T) |G(x + iT)|/|G(sigma1 + iT)| <= P G(x)/G(sigma1), Lam1(T) := Re (G'/G)(sigma1 + iT).
*Proof.* D(u, T) := Re (G'/G)(u + iT) - g1(u) >= 0 is nonincreasing in u ((1.2)). log|G(sigma1 + iT)/G(x + iT)| = log(G(sigma1)/G(x)) + int_x^{sigma1} D(u, T) du >= log(G(sigma1)/G(x)) + (sigma1 - x) D(sigma1, T).
With D := D(sigma1, T), a := sigma1 - x: the left side is <= (G(x)/G(sigma1)) (P + D) e^{-aD}, and (P + D) e^{-aD} is nonincreasing in D >= 0 when aP >= 1. QED
**To bound** (section 6): E := [ (2/tau)|Rem_1| + (Lam0 + Theta)|Rem_0| ]/|A|, Theta := theta_m + e_G + e_D. In Rem_j write the real variable r = r0 + rho < -c, r' := -r > c; the integrand has modulus
|r + iy|^j e^{-(r'^2 - y^2)/tau} |Lambda(sigma1 - r' + iT')|, with (2/tau)|r + iy| <= (2/tau) r' + theta_m. Z_d := zeta(3/2)^d.

**(5a) Reflected range r' >= h.** |Lambda(sigma1 - r' + iT')| = |Lambda(r' - sigma1 + 1 + iT')| (functional equation and conjugation) <= Z_d |G(x + iT')|, x := r' - sigma1 + 1 >= 3/2. Also x + eta0 = sigma1 + r', and
e^{-(r'^2 - y^2)/tau} |G(sigma1 + r' + iT')| = |e^{-(rc + rho')^2/tau} G(w0 + rho')| = |C0| e^{-b rho'^2 + Re R3(rho')} <= |C0| e^{-b rho'^2 + omega(rho')}, rho' := r' - r0 >= h - r0 (the Gaussian is even in r; this is (2c) at +r').
So the range contributes at most Z_d int_{rho' >= h - r0} q(r') [ (2/tau)(r0 + rho') + 2 theta_m + e_G + e_D + Lam0 ] e^{-b rho'^2 + omega(rho')} d rho' / (sqrt(pi tau) g_A),  q(r') := |G(x + iT')|/|G(x + eta0 + iT')|.
**How the two referees' repairs are combined.** v1 used 'q is nonincreasing in x' from x = 3/2, which needs Re psi' >= 0 at the Gamma_R argument 3/4: true, but unproved in v1. Referee A supplies the missing lemma ((1.2')); referee B removes the need for it at the edge.
v2 uses BOTH: the proof below follows referee B (monotonicity of Re (G'/G) is used only for u >= sigma1, far from the edge, at the price of the constant g31 := max(1, G(3/2)/G(sigma1))), and (1.2') is the proof of that monotonicity (instead of citing Polya's criterion).
Reason: B's route keeps the load off an inequality whose margin at x = 3/4 is only 1/36 in the numerator, and costs nothing (g31 = 1 in every case computed for m >= 13 at eta0 = 17, and the term is below 1e-60); A's lemma makes the file self-contained. The CC keeps a guard check of (1.2') at the edge anyway.
- *Case r0 <= h/2.* Then rho' >= h/2 >= r0, r0 + rho' <= 2 rho', omega = omega_+, Lam0 = 2 r0/tau <= h/tau, q <= G(x)/G(x + eta0) by (R1), and the real ratio G(x)/G(x + eta0) is nonincreasing in x (g1 is increasing), so q <= R_refl := G(3/2)/G(3/2 + eta0):
  **E_a1(tau) := Z_d R_refl [ (2/tau) J_1 + (h/tau + 2 theta_m + e_G + e_D) J_0 ]/(sqrt(pi tau) g_A),   J_j := int_{h/2}^{inf} (2 rho)^j e^{-b rho^2 + omega_+(rho)} d rho.**
- *Case r0 > h/2.* Then Lam0 > h/tau >= 2h and 2/tau < 2 Lam0/h, so the bracket is <= Lam0 (2 + (2/h)|rho'|) + 2 theta_m + e_G + e_D. For q, with x = r' - sigma1 + 1 >= 3/2 and x + eta0 - sigma1 >= h:
  if x <= sigma1: q = exp(-int_x^{sigma1} Re(G'/G)) exp(-int_{sigma1}^{x + eta0} Re(G'/G)) <= (G(x)/G(sigma1)) e^{-h Lam1} by (R1) on the first piece and Re (G'/G)(u + iT') >= Lam1 for u >= sigma1 ((1.2')) on the second;
  G is log-convex, so G(x)/G(sigma1) <= max(G(3/2), G(sigma1))/G(sigma1); if x > sigma1: q <= e^{-eta0 Lam1} <= e^{-h Lam1} (eta0 >= h). In both cases **q <= g31 e^{-h Lam1(T')}, g31 := max(1, G(3/2)/G(sigma1)).**
  By (2.1): Lam0 q <= (Lam1 e^{-h Lam1}/(1 - p1/4)) g31, and Lam1 >= (1 - p1/4) Lam0 > 2h(1 - p1/4), Lam1 >= P. With **P2 := max(P, 2h(1 - p1/4))** (>= 1/h) and x e^{-hx} decreasing beyond 1/h:
  **E_a2(tau) := Z_d g31 e^{-h P2} [ (P2/(1 - p1/4)) (2 Jf_0 + (2/h) Jf_1) + (2 theta_m + e_G + e_D) Jf_0 ]/(sqrt(pi tau) g_A),   Jf_j := int_R |rho|^j e^{-b rho^2 + omega(rho)} d rho.**
  (This single inequality replaces the published sub-case analysis in Q and |T| and the constants 2^20, 0.631, 0.893, 0.894.)
  (P2 may be computed with the p1 of the degree m itself, also inside an envelope run: x e^{-hx} is decreasing on [1/h, inf), so either choice of p1 gives a valid bound; the per-m value is the sharper one and is the one specified.)

**(5b) Strip range c < r' < h, i.e. sigma := sigma1 - r' in (-1/2, x_c).**
*Claim.* For -1/2 <= sigma <= 3/2 and real T: |Lambda(sigma + iT)| <= Z_d max(1, 1/gamma2) |G(sigma + 2 + iT)|, gamma2 := G(7/2)/G(3/2).
*Proof.* F(s) := Lambda(s)/G(s + 2) is entire. On Re s = 3/2: |Lambda| <= Z_d |G(3/2 + iT)| <= Z_d |G(7/2 + iT)|/gamma2 by (R1). On Re s = -1/2: |Lambda(-1/2 + iT)| = |Lambda(3/2 - iT)| <= Z_d |G(3/2 + iT)| = Z_d |G(s + 2)|.
Inside the strip |Lambda| <= B_Lambda, and 1/G(s + 2) is a finite product of exponentials and reciprocal Gamma functions, each entire of order 1, so |F(s)| <= exp(C |T| log(2 + |T|)).
F_delta(s) := F(s) e^{delta (s - 1/2)^2} tends to 0 as |T| -> inf in the strip and |F_delta| <= e^{delta} Z_d max(1, 1/gamma2) on both edges; maximum principle on tall rectangles; let delta -> 0. QED
For sigma in [3/2, x_c): |Lambda| <= Z_d |G(sigma + iT)| (Dirichlet series). G is log-convex on the reals, so on [3/2, xm], xm := max(7/2, x_c), it is at most max(G(3/2), G(xm)). By (R1) and (R2) (xm <= sigma1 - 1/P by (1.3)), for all sigma in (-1/2, x_c):
  |Lambda(sigma + iT')| <= kappa_s |G(sigma1 + iT')|,   Lam1(T') |Lambda(sigma + iT')| <= kappa_s P |G(sigma1 + iT')|,   **kappa_s := Z_d max(1, 1/gamma2) max(G(3/2), G(xm))/G(sigma1).**
With (2d) (the factor e^{y^2/tau} cancels against |e^{-(r + iy)^2/tau}| = e^{-(r'^2 - y^2)/tau}), (2.1), (2/tau)|r + iy| <= (2/tau) h + theta_m and int_c^h e^{-r'^2/tau} dr' <= (tau/(2c)) e^{-c^2/tau}:
  **E_b(tau) := kappa_s [ (2/tau) h + 2 theta_m + e_G + e_D + P/(1 - p1/4) ] (tau/(2c)) e^{-c^2/tau}/(sqrt(pi tau) g_A).**
**e_R := sup_tau (max(E_a1, E_a2) + E_b)/(1 - rem0)**, rem0 := sup_tau (max(E_a1, E_a2) + E_b) (|Rem_0/A| is bounded by the same expressions because Lam0 + Theta >= 1; requirement rem0 < 1).
FLOAT (eta0 = 17, x_c = 2): e_R = 1.0e-24 (m = 1; E_a1 dominates, as in the published 1.7e-23), 9.5e-28 (2), 5e-34 (3), 7e-38 (4), 1e-63 (12), 1.5e-74 (16), 4e-127 (32); with x_c = 4: 3e-236 (64), below 1e-300 beyond.
kappa_s/Z_d = 0.043 at m = 1; R_refl = 1.03e-6 at m = 1 (the published R17).

## 6. Assembly. Statement

|A| > |Rem_0| (rem0 < 1), so Lambda_tau(s) != 0, and Lambda_tau'/Lambda_tau - B/A = ((2/tau) Rem_1/A - (B/A) Rem_0/A)/(1 + Rem_0/A). |B/A| <= |M| + e_D <= |Lc| + e_G + e_D <= Lam0 + Theta. So the difference is at most e_R, and
Re Lambda_tau'/Lambda_tau >= Re M - e_D - e_R >= P - e_G - e_D - e_R.

**Lemma L-SYMM.** Let m >= 1, eta0, x_c, N0 as in (1.3), and suppose the requirements hold: P > 0, p1 < 2, (sigma1 - xm) P >= 1, Glow - eps_0 > 0, |S0|bound < 1, rem0 < 1 (each for all tau in (0, 1/2]). Then for all real T and all tau in (0, 1/2]:
Lambda_tau(sigma1 + iT) != 0 and
  **2 L_eta0(tau, 2T) >= P_m(eta0) - e_G - e_D - e_R,   P_m(eta0) = sum_{j in J_m} [psi(sigma1 + 11 j/2) - log 2 pi] + n_R (1/2)[psi((sigma1 + nu)/2) - log pi].**
At tau = 0 directly: 2 L_eta0(0, 2T) >= P_m - (m+1)|zeta'/zeta(sigma1)|.
The functional equation enters through |eps| = 1 in (5a) and in the Claim of (5b), and in section 2 only through the growth bound of (2b) (where finite order would do instead). Sections 3 and 4 do not use it.

**Both signs (referee B item 5; gate: eps_m = -1 exactly for m = 3, 5 mod 8, i.e. m = 3, 5, 11, 13, 19, 21, ...; +1 for all even m and m = 1, 7 mod 8).** For eps = -1:
(i) DESIGN (I3')(c) gives Phi(-u) = -Phi(u) with Phi real; phi := i Phi satisfies conj phi(-u) = phi(u) and has doubly exponential decay, so de Bruijn's theorem (I4) applies to i H_t, which has the zeros of H_t.
(ii) H_t is odd; the origin is a real zero of odd order for every t and enters C1, C2 and L_eta as a real zero with a favourable sign; Lemma S(a) is only applied at height Y > 0.
(iii) Lambda_tau(s) = eps Lambda_tau(1 - s) (the Gaussian is even), so (3.3) of the published paper holds with moduli.
(iv) In this file: sections 2-4 never use the value of eps; (5a) and the Claim use |Lambda(s)| = |Lambda(1 - s)| only; section 9 (Z') uses moduli only.
(v) The forced zero Lambda(1/2) = 0 lies at distance sigma1 - 1/2 from the line Re s = sigma1 and is one of the zeros whose pull is measured. The trivial zero L(0, Sym^m Delta) = 0 for m = 0 mod 4 (pole of Gamma_R(s) at 0) does not touch Lambda, which stays entire.
Every constant e_G, e_D, e_R, and hence every c_m, is the same for both signs. Nothing in section 11 of the published paper depends on the degree.

**Use (C3 of [P] section 6).** With a budget B >= e_G + e_D + e_R: Lcal0 := (P_m - B)/2, G0 := Lcal0/eta0 - 2/(eta0^2 - 1); if G0 > 0 then Lambda(Sym^m Delta) <= c := log(1 + 2 G0)/(4 G0) (c' = 1/2 > c in (HL)).

## 7. Monotonicity (what lets a finite computation cover a range of m)

Write m <| m' if m < m' are in the same class (both odd; both 0 mod 4; both 2 mod 4). Then G_{m'} = G_m * (extra Gamma_C factors), so every function of (1.1) for m' is the one for m plus nonnegative terms, except g and g1, which gain terms of either sign and positive sign respectively at x >= 2
(psi(2 + mu) > log 2 pi for mu >= 11/2: psi(7.5) = 1.947 > 1.838).

| quantity | in m (same class, m <| m') | in sigma1 (m fixed) | used how |
|---|---|---|---|
| P = g1(sigma1) | increasing | increasing | per m, exact |
| p1, q2(sigma1), omega_+, omega_-, omega_far, omega_c, c1, K_S | nondecreasing | nonincreasing (omega_far: fixed x_c) | envelope |
| b- = 1/tau - p1/2, Glow | nonincreasing | nondecreasing | envelope |
| eps_j(n; B) | nondecreasing | nonincreasing | envelope |
| d_d(n), zeta(x_c)^d, T_c | T_c: not monotone termwise, but sum_{n > N0} d_d(n) n^{-x_c} is nondecreasing in d | - | envelope |
| e_G, e_D (the bounds of sections 3, 4), 1/g_A | nondecreasing | nonincreasing | **envelope: the values at m' bound those at every m <| m'** |
| theta_m, Z_d | increasing | - | per m, exact |
| R_refl, G(3/2)/G(sigma1), kappa_s/Z_d, gamma2 | not monotone in a useful direction | - | per m, closed form |
| J_j, Jf_j | nondecreasing | - | envelope |
| e_R | - | - | per m from closed forms, with J, Jf, g_A, e_G, e_D of the envelope |

Proof of the envelope row: each of e_G, the two brackets of section 4, and 1/g_A is a composition of functions that are nondecreasing in omega (pointwise), in p1, in d_d(n) and in T_c, and nonincreasing in Glow and b; the block-S closed forms are nondecreasing in c1, K_S, p1.
(T_c as defined is a tail sum of nonnegative terms d_d(n) n^{-x_c}, n > N0, each nondecreasing in d.)
**Consequence.** For a block M' < m <= M and each class, one tau-cover run at the largest member m_K of the class in the block gives (e_G^env, e_D^env, g_A^env, J^env); then for every m in the block and class
2 L_eta0 >= P_m - e_G^env - e_D^env - e_R(m; env), and c_m <= c(P_m - B_block). P_m is increasing along each class, so within a block and class the worst c is at the smallest m.
Not monotone across classes: the three classes are run separately. No statement "for all m" is made: beyond m*_B the bound |S0| < 1 fails (section 4) and the envelope does not exist at this height.
**Envelope rules (v2; referee B item 4).** (E1) An envelope never spans a class boundary: each (block, class) pair has its own run at its own largest member m_K. (E2) An envelope never spans a change of (x_c, N0): no block contains both m <= 32 and m >= 33.
(E3) Coverage: every m in the claimed range is assigned to exactly one (block, class) with m <= m_K and m, m_K in the same class (a CC check). (E4) c_m is computed for every m separately from P_m (a ball), e_R(m) and the block budget; no monotonicity of c_m in m is used anywhere
(c_m is not monotone across block edges: c_201 > c_200 and c_251 > c_250 in floats). (E5) P2 uses the per-m p1 ((5a)). (E6) T_c and TL_c are tail sums of nonnegative terms d_d(n) n^{-x_c}, d_d(n) Ln n^{-x_c}, each nondecreasing in d; omega1 and K1_S are nondecreasing in m within a class like omega and K_S; Bd is nondecreasing in omega_c and nonincreasing in b.

## 8. Weak points for the referee

1. (2a)-(2d): the complex saddle. Check the half-plane invariance (uses Re (G'/G)(x + iT) >= g1(x) for the Gamma_R half-argument too), the contraction constant, and (2d).
2. (2c): omega for -c - r0 <= rho < -c uses Re(w0 + u) >= x_c + |rho| - |u|; and N_j is defined on rho >= -c - r0 while G_j is over R (the difference on rho < -c - r0 is inside eps_j because omega >= 0 there).
3. Section 4 tail: the two-piece bound of n^{-sigma1 - r0 - rho} and the definition of T_c (a difference of large numbers for big d: the CC computes it in balls and checks the radius).
4. (R2): the direction of the monotonicity of D(u, T) in u.
5. (5a) case 2: "Re (G'/G)(u + iT') >= Lam1 for u >= sigma1" (real part increasing in u) and the use of P2.
6. (5b): growth of 1/G(s + 2) by "order 1" instead of an explicit formula (the published text used an explicit formula at integer abscissa; with Gamma_R that is not available, and not needed since e^{delta s^2} absorbs any order below 2).
7. (1.5): the m-uniform far bound, used only for tails of integrals and for K_S.
8. Section 7: T_c monotonicity and the claim that every bracket is monotone in omega.
9. (v2) The integration-by-parts tail of section 4 and its block-S closed forms: new in round 2, read by no referee.
10. (v2) Section 9, Proposition Z' written out. (v3: read line by line by referee C; the (up) step replaced by C's proof.) Item 9 was also read by referee C (HOLDS WITH FIX, fixes applied in v3).

## 9. Proposition Z' at degree d, in full (v2; replaces the substitution list of DESIGN-SYMM section 3)

**Proposition Z'.** Let K = [t-, t+] be a compact subset of (0, 1/2) and 0 < y1 <= 1. There is X0 = X0(m, K, y1) such that H_t(x + iy) != 0 for all t in K, |x| >= X0, y1 <= |y| <= 1. Only existence is used.
*Proof.* By the symmetries of the zero set take x = 2T > 0, y > 0. Put a1 := (1 + y)/2 in [(1 + y1)/2, 1], w := a1 + iT, Lc := (G'/G)(w), ell := Re Lc, th := Im Lc, S := |G(w)|. 'o(1)' means: tends to 0 as T -> inf uniformly in t in K and y in [y1, 1]; C, c are positive constants depending on (m, K, y1) only.
(Z0) *Stirling.* For bounded real a and b >= 1: Re psi(a + ib) = log b + O(1/b), Im psi(a + ib) = pi/2 + O(1/b); psi'(a + ib) = O(1/b) for all real a (by the bound in (up) below). Each Gamma_C factor is taken at imaginary part T; **the Gamma_R factor is Gamma((s + nu)/2), taken at imaginary part T/2** (referee B (ii)).
So ell = n_C (log T - log 2 pi) + n_R (1/2)(log(T/2) - log pi) + o(1) = (d/2) log T + O(1) -> inf, and |th| <= d pi/4 + o(1).
(Z1) By (3.3) of the published paper, |H_t(x + iy)| = |Lambda_t(a1 + iT)| = (pi t)^{-1/2}|W|, W := int_R e^{-(sigma - a1)^2/t} Lambda(sigma + iT) d sigma.
(Z2) *Crude size in the strip.* For -1 <= sigma <= 2, T >= 2: |Lambda(sigma + iT)| <= C T^A e^{-d pi T/4} for some A = A(m). (On [-1/2, 3/2] by the Claim of (5b); on [3/2, 2] by the Dirichlet series; on [-1, -1/2] by the functional equation; then |Gamma(a + ib)| <= C b^{a - 1/2} e^{-pi b/2} for each factor, with b = T or T/2: the exponentials multiply to e^{-(n_C pi/2 + n_R pi/4) T}.)
(Z3) *Gamma bounds.* (low) S >= c T^{-A} e^{-d pi T/4}. (ratio) For real |r| <= T^{1/4}: G(w + r) = G(w) exp(r Lc + D(r)), |D(r)| <= (r^2/2) sup |(G'/G)'| <= C d r^2/T <= C T^{-1/2}.
(up, all real r; referee B (iii), proof by referee C) For every real r and T >= 2: log|G(w + r)| - log S = r ell + Re int_0^r (r - u)(G'/G)'(w + u) du. Since psi'(z) = sum_{n>=0} (z + n)^{-2} and
  sum_{n in Z} ((a + n)^2 + b^2)^{-1} = (pi/b) sinh(2 pi b)/(cosh(2 pi b) - cos(2 pi a)) <= pi coth(pi b)/b, we have **|psi'(a + ib)| <= pi coth(pi b)/b for all real a** (b > 0).
  Hence |(G'/G)'(w + u)| <= (pi/T)(n_C coth(pi T) + (n_R/2) coth(pi T/2)) <= (pi d/(2T)) coth(pi) for every real u, and **|G(w + r)| <= S exp(r ell + 0.79 d r^2/T) <= S exp(r ell + d r^2/T).**
  (No constant C and no term C|r|/T; the same bound gives the psi' = O(1/b) of (Z0) for all real a.) Consequently, **for T > 2 d t+** and real lam with |lam| <= 2 ell:
  int_R e^{-r^2/t + r lam + d r^2/T} dr = sqrt(pi/(1/t - d/T)) e^{lam^2/(4 (1/t - d/T))} <= (1 + o(1)) sqrt(pi t) e^{(t/4) lam^2}     (this bounds int e^{-r^2/t} e^{-r(ell - lam)} |G(w + r)|/S dr)
(the quadratic coefficient is 1/t - d/T >= 1/(2t); the exponent is (t/4) lam^2/(1 - d t/T) = (t/4) lam^2 + O(lam^2/T), and lam^2/T = O(log^2 T/T) -> 0).
(Z4) *Split* W = W_L + W_mid + W_R over sigma <= -1, -1 < sigma < 2, sigma >= 2. On sigma >= 2, Lambda = sum_n lambda(n) n^{-s} G(s) absolutely, so W_R = E_1 - E_1^{<2} + sum_{n>=2} lambda(n) J_n, with
E_1 := int_R e^{-(sigma - a1)^2/t} G(sigma + iT) d sigma, E_1^{<2} its part over sigma < 2, J_n := int_{sigma >= 2} e^{-(sigma - a1)^2/t} n^{-sigma - iT} G(sigma + iT) d sigma. On sigma <= -1: |Lambda(sigma + iT)| = |Lambda(1 - sigma - iT)| <= zeta(2)^d |G(1 - sigma + iT)|.
(Z5) *Sizes.* Write sigma = a1 + r.
- Main term. On |r| <= T^{1/4}, by (ratio): int e^{-r^2/t} G(w + r) dr = G(w)[sqrt(pi t) e^{t Lc^2/4} + err], |e^{t Lc^2/4}| = e^{(t/4)(ell^2 - th^2)} >= e^{(t/4) ell^2} e^{-t+ d^2 pi^2/64}(1 - o(1)), |err| <= C T^{-1/2} sqrt(pi t) e^{(t/4) ell^2} + (mass of the Gaussian model outside |r| <= T^{1/4}).
  The part |r| > T^{1/4} of E_1, and the model mass there, are o(1) sqrt(pi t) e^{(t/4) ell^2} S by (up), once T^{1/4} > t+ ell (the Gaussian in r is centred at t ell/2). Hence |E_1| >= S sqrt(pi t) e^{(t/4) ell^2} (e^{-t+ d^2 pi^2/64} - o(1)).
- Terms n >= 2 (referee B (i), explicit constant). For sigma >= 2: sum_{n>=2} d_d(n) n^{-sigma} = 2^{-sigma} sum_{n>=2} d_d(n) (2/n)^sigma <= 2^{-sigma} sum_{n>=2} d_d(n) (2/n)^2 = 4 (zeta(2)^d - 1) 2^{-sigma}, because (2/n)^sigma is nonincreasing in sigma for n >= 2.
  So |sum_{n>=2} lambda(n) J_n| <= 4 (zeta(2)^d - 1) 2^{-a1} int e^{-r^2/t} 2^{-r} |G(w + r)| dr <= C S sqrt(pi t) e^{(t/4)(ell - log 2)^2} (1 + o(1)) <= C S sqrt(pi t) e^{(t/4) ell^2} 2^{-(t/2) ell}.
- E_1^{<2}: here r < 2 - a1 <= 3/2, and for r < 3/2, e^{r ell} <= e^{(3/2) ell} (ell > 0); by (up), |E_1^{<2}| <= C S sqrt(pi t) e^{(3/2) ell}.
- W_L: put 1 - sigma = a1 + r', r' >= 2 - a1 >= 1; then sigma - a1 = -(r' + y). |W_L| <= zeta(2)^d int e^{-(r' + y)^2/t} |G(w + r')| dr' <= C S e^{-y ell} int e^{-u^2/t + u ell + ...} du <= C S sqrt(pi t) e^{(t/4) ell^2} e^{-y1 ell} (u = r' + y).
- W_mid: |W_mid| <= 3 C T^A e^{-d pi T/4} <= C T^{2A} S by (Z2) and (low).
(Z6) *Conclusion.* |W|/(S sqrt(pi t) e^{(t/4) ell^2}) >= e^{-t+ d^2 pi^2/64} - o(1) - C e^{-y1 ell} - C 2^{-(t-/2) ell} - C e^{(3/2) ell - (t-/4) ell^2} - C T^{2A} e^{-(t-/4) ell^2}.
Every subtracted term tends to 0 as T -> inf uniformly on K x [y1, 1] (ell >= (d/2) log T - C, so e^{-(t-/4) ell^2} beats every power of T). The constants in (Z0)-(Z3) do not contain t; the others are continuous in t on K. QED
(The leading constant e^{-t+ d^2 pi^2/64} is small for large d, about 4e-6 at d = 13, t = 1/2, but positive; only existence of X0 is used. y1 > 0 is needed for the reflected series, as in degree 2. The sign eps enters through moduli only.)
