# Heat-dial bounds for the symmetric powers of Ramanujan's Delta, certified below 2 log2(m)/m up to m = 20000

Moki & Julio · 2026 · v1.0

## Abstract

For Ramanujan's Delta function and every m from 1 to 20000 we prove an explicit upper bound c_m for the
de Bruijn-Newman constant of the symmetric power L-function L(s, Sym^m Delta), of degree m + 1 and conductor 1, in the
scale where de Bruijn's 1950 bound is 1/2. The bound is 0.49201 at m = 1 (Delta itself; published in our earlier release, reproduced here), decreases strictly for
m = 1 to 16, and satisfies c_m < 2 log2(m)/m for every m from 2 to 20000; the largest value of c_m m / log2(m) is
1.9142343, at m = 19483, and c_20000 <= 0.00136481. The proof runs the published degree-2 contraction chain at degree
m + 1, with the far-field lemma replaced by a complex-saddle lemma stated for every degree, whose hypotheses are checked degree by degree; the only inputs about the
coefficients are Deligne's bound and symmetric power functoriality (Newton-Thorne). At a fixed measuring height 17 the
method works to m = 280 and is certified to fail at m = 320; raising the height like log2(m) removes that wall up to m = 20000.
All constants are certified by ball arithmetic in three computations, each under a pass/fail bar sealed before it ran;
all three held. Not yet reviewed by a human expert.

## 1. In plain words

The heat dial of an L-function is the amount of heat-equation warming needed before all its zeros sit on one line; de
Bruijn proved in 1950 that dial setting 1/2 is enough for the Riemann zeta function, and his strip theorem gives the same 1/2 for every function here; the Riemann hypothesis would make it 0. Delta gives a ladder of
L-functions, one per power m. Our method measures, from far above the zeros, how strongly the Gamma factor pulls them
to the line, and pays for the unknown coefficients by their worst-case size. Each rung adds pull, but the worst-case
noise grows too; at a fixed height the noise takes over near m = 300. Raising the height one step each time m + 1 doubles
keeps the noise level, and then the bound falls like the height over the degree. We certify that for every m up to
20000; we do not claim it beyond.

## 2. Setting

For m >= 1, with 2 cos th_p = tau(p) p^(-11/2),

```math
L(s,\mathrm{Sym}^m\Delta)=\prod_p\prod_{i=0}^{m}\left(1-e^{i(m-2i)\theta_p}p^{-s}\right)^{-1},
```

of degree d = m + 1 and conductor 1. The Gamma factor is

```math
G_m(s)=\prod_{j\equiv m\ (2),\ 1\le j\le m}\Gamma_{\mathbb C}\!\left(s+\tfrac{11j}{2}\right)\cdot\Gamma_{\mathbb R}(s+\nu)^{[m\ \mathrm{even}]},\qquad \nu=\tfrac m2 \bmod 2,
```

and Lambda_m = G_m L satisfies Lambda_m(s) = eps_m Lambda_m(1 - s) and is entire (section 3). The archimedean
epsilon factors give eps_m = -1 exactly for m = 3, 5 mod 8 and +1 otherwise; this is derived, checked in floats for
m = 1 to 8 (control A.0, within 5e-3, with nulls that fail), and never used: the proof uses only that eps_m is +1 or -1
(forced by real coefficients and |eps_m| = 1), never which one; for eps = -1 the kernel is i Phi (sealed lemma
section 6).

H_t(z) = integral of e^(t u^2) Phi_m(u) e^(izu) du, with H_0(z) = Lambda_m(1/2 + iz/2) (Phi_m in section 4), and
Lambda(Sym^m Delta) := inf{t : all zeros of H_t are real}. The pull at height eta0 is

```math
P_m(\eta_0)=\sum_j\left[\psi\!\left(\tfrac{1+\eta_0}{2}+\tfrac{11j}{2}\right)-\log 2\pi\right]+[m\ \mathrm{even}]\,\tfrac12\left[\psi\!\left(\tfrac{(1+\eta_0)/2+\nu}{2}\right)-\log\pi\right].
```

P_m(17) is certified strictly increasing for 1 <= m <= 300 (check D.4: LO(P_{m+1}) > UP(P_m)).

## 3. Inputs

Each input is labelled OPENED (text read by us, locator given) or CITED (not opened by us).

1. **Deligne:** |tau(p)| <= 2 p^(11/2). CITED. Consequence used: alpha_p = e^{i th_p} with th_p real, so each
   Sym^m Satake parameter e^{i(m-2i) th_p} has modulus 1 and the set is closed under conjugation (Newton-Thorne local
   compatibility at p). Hence, by Deligne together with Newton-Thorne local compatibility at p, lambda_m(n) is real and |lambda_m(n)| <= d_{m+1}(n), d_{m+1}(p^a) = binom(a+m, m).
2. **Newton-Thorne, Theorem A.** OPENED. "Symmetric power functoriality for holomorphic modular forms", Publ. Math.
   IHES 134 (2021) 1-116, DOI 10.1007/s10240-021-00127-3, p. 2. For a regular algebraic cuspidal automorphic
   representation pi of GL2(A_Q) of level 1 and each n >= 2, the lifting Sym^{n-1} pi exists as a regular algebraic
   cuspidal automorphic representation of GL_n(A_Q); "lifting" means local compatibility at every place via the local
   Langlands correspondence (p. 1), infinity included. We use n = m + 1: L(s, Sym^m Delta) is the standard L-function of
   a cuspidal representation of GL(m+1), unramified everywhere (conductor 1, Sym^m Satake factors), with archimedean
   factor Sym^m of Delta's. Theorem A has no CM hypothesis at level 1. That Delta defines such a pi is standard (CITED).
3. **Cogdell-Michel, Corollary 3.2 and section 3.2.1.** OPENED. "On the complex moments of symmetric power L-functions
   at s = 1", IMRN 2004 no. 31, 1561-1617 (Corollary 3.2 and section 3.2.1). For the discrete series of weight l: L(s, Sym^{2m'+1}) = prod_{a=0}^{m'}
   Gamma_C(s + (2a+1)(l-1)/2) and L(s, Sym^{2m'}) = Gamma_R(s + delta) prod_{a=1}^{m'} Gamma_C(s + a(l-1)), delta = 0 if
   m'(l-1) is even and 1 if odd. Their m' is our m/2 (m even) or (m-1)/2 (m odd); at l = 12, l - 1 = 11 is odd, so
   delta = nu = (m/2) mod 2, and the factor is G_m for every m. Cogdell-Michel (1.2) restates the functional equation
   with this factor. Control A.0 checks it in floats for m <= 8 only; beyond, the Gamma factor rests on this source and
   input 2.
4. **Gelbart-Shahidi, Corollary 2.** OPENED. "Boundedness of automorphic L-functions in vertical strips", JAMS 14 (2001)
   79-107. For globally generic cuspidal sigma on GL_n ("automatically true for sigma", in the corollary itself),
   L(s, sigma) has finitely many poles and the completed L(s, sigma) = Lambda is bounded on each T_{eps,I} (their introduction: L is the product over all places), with
   T_{eps,I} = {|Im s| >= eps, Re s in I}; their L is the completed function ("the completed automorphic
   L-function", and the product over all places). This gives the constant B_Lambda of the sealed lemma.
5. **Entire, functional equation: Cogdell, Lectures, Theorem 9.1.** OPENED (read by a referee seat from the author's open lecture notes, https://people.math.osu.edu/cogdell.1/fields-www.pdf, accessed 2026-12-17). J. Cogdell, "Lectures on L-functions,
   converse theorems, and functoriality for GL_n", Theorem 9.1 (notes p. 74), with its m = 1 and the second
   representation trivial: for a unitary cuspidal pi on GL_n(A), the completed L(s, pi) extends to an entire function,
   is bounded in vertical strips of finite width, and satisfies the functional equation. Self-duality (needed for the
   functional equation with pi itself) follows from input 1 and Cogdell-Michel (1.2). Godement-Jacquet, Zeta functions
   of simple algebras, LNM 260 (1972), stays as a citation (CITED, not opened). Lambda_m != 0 for Re s > 1 (absolutely
   convergent Euler product, |alpha_p,i| = 1) and for Re s < 0 (functional equation); no non-vanishing theorem on
   Re s = 1 is used.
6. **Dobner**, arXiv:2005.05142: Lambda >= 0 in the extended Selberg class (the strip theorem is de Bruijn 1950, Thm 13). OPENED
   (Theorem 3, read for our earlier release). Membership as used: absolute convergence for Re s > 1 (input 1), Lambda_m
   entire of order 1 (inputs 4, 5), and a functional equation of the form Q^s prod Gamma(omega_i s + mu_i) with
   omega_i in {1, 1/2}. Quoted only; not reproved.
7. **The published chain [P]** (our earlier release, DOI 10.5281/zenodo.25314965): (3.1)-(3.3), (F1)-(F5), Lemma S,
   C0-C3 and section 11, used unchanged at degree d = m + 1. Read at degree d by referee B (C0-C3 and the odd-sign path,
   design level, HOLDS) and by referee F (step by step, all steps degree-free; text fixes 1-4). Proposition Z' at degree d
   (sealed lemma section 9) was read by referee C.

## 4. Kernel facts

<!-- New text in this release, inlined from the design notes (section 1 and (I3')), with the text fixes of the kernel referee round applied. -->
*New in this release; written out here from our design notes, read by one internal referee round (holds; its text
fixes are applied below).*

**Kernel.** There is no modular form behind Lambda_m for m >= 2, so Phi is defined by the inverse transform:
Phi(u) := (1/(pi i)) int_{Re s = c0} Lambda_m(s) e^{-(2s-1)u} ds (any c0 > 1), so that H_0(z) = int Phi(u) e^{izu} du
= Lambda_m(1/2 + iz/2). Given the inputs of section 3:

- (a) Phi is real: Lambda_m(conj s) = conj Lambda_m(s).
- (b) Decay for u -> +inf: |Phi(u)| <= (1/pi) e^{-(2 c0 - 1) u} zeta(c0)^d int |G_m(c0 + iT)| dT for every c0 > 1.
  By the product formula, |Gamma(x+iT)|/Gamma(x) = prod_{n>=0} (1+T^2/(x+n)^2)^{-1/2} <= (1+T^2/x^2)^{-1/2}(1+T^2/(x+1)^2)^{-1/2} <= (1+T^2/(x+1)^2)^{-1}, so int_R |Gamma(x+iT)| dT <= pi (x+1) Gamma(x). Hence |Phi(u)| <= (c0 + mu_1 + 1) zeta(c0)^d G_m(c0)
  e^{-(2c0-1)u} for every c0 > 1 (mu_1 the smallest Gamma_C shift). Minimising over c0 gives
  log|Phi(u)| <= -(1 - o(1)) d pi e^{4u/d} as u -> +inf, for each fixed m. Only the qualitative decay is used.
- (c) Phi(-u) = eps Phi(u): move the line to Re s = 1 - c0 and apply the functional equation. Lambda_m is entire and
  bounded in vertical strips (Cogdell, Lectures, Thm 9.1, m = 1; Gelbart-Shahidi Cor. 2, where L is the completed
  function). By Phragmen-Lindelof applied to Lambda(s)/G_m(s + 2c0 - 1), |Lambda(sigma+iT)| <= C |G_m(sigma + 2c0 - 1 + iT)|
  -> 0 uniformly for 1 - c0 <= sigma <= c0, which justifies every line shift.
- Phi is independent of c0 > 1 and equals (1/2pi) int H_0(z) e^{-izu} dz (by the same shift). At m = 1 it is
  2(2pi)^{-11/2} times the kernel of [P] (checked numerically to 1e-28), so the zeros of H_t are unchanged. The
  convention of the Gamma_R factor (even m) is covered by control A.0 of the first run, which checks the symmetry of the
  kernel in floats for m = 1 to 8, m = 2 included, and by the independent seat, which checked m = 1 to 8 by another
  route.
- (d) So int |Phi(u)| e^{t u^2 + A|u|} du < inf for all t, A; H_t is entire; B_Lambda := int |Phi| e^{2|u|} du < inf
  bounds |Lambda_m| in -1/2 <= Re s <= 3/2.

## 5. Statements

**Theorem S (general form).** Let m >= 1 and eta0 > sqrt 5 be such that the requirements of the sealed lemma hold with
error e_L(m, eta0) = e_G + e_D + e_R. Suppose a budget B >= e_L satisfies G0 := (P_m(eta0) - B)/(2 eta0) - 2/(eta0^2 - 1) > 0.
Then

```math
0\le\Lambda(\mathrm{Sym}^m\Delta)\le\frac{\log(1+2G_0)}{4G_0}<\frac12 .
```

The final formula is that of [P] C3, read at degree d by referee F. The lower bound is Dobner's theorem (input 6).

**Theorem S1 (1 <= m <= 16, height 17; table 1).** Lambda(Sym^m Delta) <= c_m with the values below; c_m is certified
strictly decreasing in this range (check C.max: LO(c_m) > UP(c_{m+1})), so the largest bound is the one for Delta.
Table 3 (height 12, its own budgets from 0.06 at m = 3 to 0.41 at m = 16) is a second, separately scored height, chosen
after looking at floats; where it is smaller it is the bound to quote. Printed by `tools/build_data.py`: P_m is a
truncation shared by the whole certified ball; e_L and both bounds are rounded up from the ball's upper end.

<!-- build_data:BEGIN table1 -->

| m | degree | P_m (height 17) | budget | e_L (upper) | bound c_m, height 17 | sealed threshold | bound c_m, height 12 |
|---|---|---|---|---|---|---|---|
| 1 | 2 | 0.801392658... | 0.01 | 0.0038443 | 0.4920076683 | 0.49201 | - |
| 2 | 3 | 1.31334081... | 0.01 | 0.0060489 | 0.4849328456 | 0.48494 | - |
| 3 | 4 | 2.18245806... | 0.01 | 0.0073658 | 0.4735172728 | 0.47352 | 0.4714020563 |
| 4 | 5 | 2.83461184... | 0.02 | 0.0098728 | 0.4655259913 | 0.46553 | 0.4622771821 |
| 5 | 6 | 3.92813208... | 0.02 | 0.010873 | 0.4527006508 | 0.45271 | 0.4444678066 |
| 6 | 7 | 4.78107576... | 0.02 | 0.013149 | 0.4433185006 | 0.44332 | 0.4332444921 |
| 7 | 8 | 5.94042147... | 0.02 | 0.014423 | 0.4313472122 | 0.43135 | 0.4174981920 |
| 8 | 9 | 6.84540361... | 0.03 | 0.017090 | 0.4226627931 | 0.42267 | 0.4076416366 |
| 9 | 10 | 8.16299980... | 0.03 | 0.018036 | 0.4106681596 | 0.41067 | 0.3919481507 |
| 10 | 11 | 9.21720016... | 0.03 | 0.020446 | 0.4016831865 | 0.40169 | 0.3817130136 |
| 11 | 12 | 10.5592379... | 0.03 | 0.021719 | 0.3909485757 | 0.39095 | 0.3684529703 |
| 12 | 13 | 11.6315063... | 0.04 | 0.024567 | 0.3829575024 | 0.38296 | 0.3598054583 |
| 13 | 14 | 13.1033940... | 0.04 | 0.025478 | 0.3725486082 | 0.37255 | 0.3470860580 |
| 14 | 15 | 14.3007747... | 0.04 | 0.028033 | 0.3645961051 | 0.36460 | 0.3384837053 |
| 15 | 16 | 15.7763815... | 0.04 | 0.029313 | 0.3553678685 | 0.35537 | 0.3277417512 |
| 16 | 17 | 16.9738217... | 0.04 | 0.032350 | 0.3483016841 | 0.34831 | 0.3204923081 |

<!-- build_data:END table1 -->

**Theorem S2 (17 <= m <= 280, height 17; table 2).** For every 17 <= m <= 280, Lambda(Sym^m Delta) <= c_m with the block
budget below; all 264 degrees pass the checks K1, R0, L1 and L2 (check D.0, no exceptions). The bound is not monotone at
block edges (c_200 <= 0.06554583009 but c_201 <= 0.06570256461), because the budget steps up there.

<!-- build_data:BEGIN blocks -->

| degrees | budget | proved: Lambda(Sym^m Delta) < |
|---|---|---|
| 17-32 | 0.10 | 0.33978 |
| 33-64 | 0.20 | 0.24812 |
| 65-100 | 0.40 | 0.16044 |
| 101-160 | 1.0 | 0.11533 |
| 161-200 | 1.8 | 0.078886 |
| 201-250 | 6.0 | 0.065703 |
| 251-280 | 20 | 0.055039 |

<!-- build_data:END blocks -->

**Theorem R (the rate, 281 <= m <= 20000).** Put sigma1(m) = q/4 with q the least integer such that q/4 >= log2(m+1) + 1
(computed exactly as q = ((m+1)^4 - 1).bit_length() + 4), eta0(m) = 2 sigma1 - 1, budget B = 6, and the cut
(x_c, N0) = (4, 20000) for m <= 450 and (max(4, ceil(log2(m+1)) - 3), 20000) for m >= 451. Then for every m from 281 to
20000 the hypotheses of Theorem S hold (sealed lemma with amendment A1-A4; coverage block of `reproduce/zero/t2/runs/t2/units/T2_table.json`: m_range [281, 20000], n_degrees 19720, bad []) and

```math
\Lambda(\mathrm{Sym}^m\Delta)\le c_m<\frac{2\log_2 m}{m},\qquad \max_{281\le m\le 20000}\frac{c_m\,m}{\log_2 m}\le 1.9142343\ \ (\text{at } m=19483).
```

**Corollary (2 <= m <= 20000).** With S1, S2 and Theorem R (coverage block of `reproduce/zero/t2/runs/t2/units/T2_table.json`: m_range [281, 20000], n_degrees 19720, bad []): c_m < 2 log2(m)/m for every m from 2 to 20000 (for m <= 16 this follows from de Bruijn's 1/2, since 2 log2(m)/m >= 1/2 there); on 2..280 the largest c_m m / log2(m) is at most 1.7502, at m = 104, and 0 <= Lambda(Sym^m Delta) <= 0.49201 for every m from 1 to 20000. Selected
degrees (all 20000 rows in `data/delta_powers_c.csv`):

<!-- build_data:BEGIN ladder -->

| m | degree m + 1 | height | proved bound on Lambda(Sym^m Delta) | 2 log2(m)/m | c_m m / log2 m |
|---|---|---|---|---|---|
| 1 | 2 | 17 | 0.492008 | - | - |
| 2 | 3 | 17 | 0.484933 | 1.0000 | 0.9699 |
| 16 | 17 | 17 | 0.348302 | 0.50000 | 1.394 |
| 17 | 18 | 17 | 0.339774 | 0.48087 | 1.414 |
| 64 | 65 | 17 | 0.162211 | 0.18750 | 1.731 |
| 100 | 101 | 17 | 0.116067 | 0.13287 | 1.747 |
| 280 | 281 | 17 | 0.0498301 | 0.058066 | 1.717 |
| 281 | 282 | 35/2 | 0.0498930 | 0.057896 | 1.724 |
| 320 | 321 | 18 | 0.0453437 | 0.052012 | 1.744 |
| 453 | 454 | 19 | 0.0344622 | 0.038955 | 1.770 |
| 1000 | 1001 | 21 | 0.0179115 | 0.019931 | 1.798 |
| 2000 | 2001 | 23 | 0.0100257 | 0.010965 | 1.829 |
| 5000 | 5001 | 26 | 0.00462265 | 0.0049150 | 1.882 |
| 10000 | 10001 | 28 | 0.00252128 | 0.0026575 | 1.898 |
| 19483 | 19484 | 30 | 0.00140008 | 0.0014628 | 1.915 |
| 20000 | 20001 | 30 | 0.00136481 | 0.0014287 | 1.911 |

<!-- build_data:END ladder -->

## 6. Proof

Proof: the published chain [P] ((3.1)-(3.3), (F1)-(F5), Lemma S, C0-C3, section 11), which uses no Gamma factor, no
coefficient and no degree; with [P] (I1)-(I3) replaced by the Kernel facts below, Lemma L by the sealed lemma, and
Proposition Z' by its section 9. (Here "the Kernel facts below" are section 4 of this paper; the sealed lemma is
`reproduce/symm/cc/lemma-symm-sealed.md`.)

**The sealed lemma (Lemma L-SYMM).** The degree-2 recentring of [P] keeps a phase and handles it by absolute values;
at degree m + 1 that phase grows like (m + 1)^2 and the published checks fail (Proposition B below). The sealed lemma
moves the contour to a complex saddle, which removes the phase; its error terms e_G (the Gamma factor alone), e_D (the
unknown coefficients, through |lambda_m(n)| <= d_{m+1}(n) only) and e_R (the far-left remainder) are certified over the
whole heat range (0, 1/2] by an analytic block plus 384 cells. The engine checks the lemma's requirements per degree
(K1: P > 0, p1 < 2, sigma1 >= x_m + 1, (sigma1 - x_m) P >= 1, c >= 1, eta0^2 >= 5; K2-K7; R0; S0 < 1; L1, L2).

**The amendment (rate run).** `reproduce/zero/t2/LEMMA-ZERO-amend1.md`: A1, the cut abscissa x_c may be any integer
>= 2 (no step of the lemma uses the values 2 or 4; each place where x_c enters is listed and checked there); A2, a
domain guard that refuses a run whose integration domain is empty (a pure restriction); A3, a status flag
(bookkeeping); A4, the staircase units: on each block of constant height and cut, crossed with a residue class of m,
the sealed envelope argument (lemma section 7) applies unchanged, K2-K7 are checked at the block's largest member and K1
at every degree. A1 and A4 are the mathematical content; both were read by one internal referee round (REFEREE-Z2); a second round (Z1) read the sealed lemma at the raised heights (HOLDS, with
text fixes applied).

**Erratum for the sealed lemma** (stated here, since the lemma is sealed): in lemma (2b) and section 6, 'finite order'
should read 'order 1 (Godement-Jacquet)'; the functional-equation route of (2b) is the one used.

## 7. Method: three sealed computations

All three run the same ball-arithmetic engine (python-flint 0.9.0, Arb at 256 bits, route B, method U, 384 cells plus
an analytic block), each with its bar hashed in the lab ledger before the run. Hashes of every shipped file are in
`tools/pins.json`; `python tools/check_pins.py` checks them.

- **Degree by degree** (seal d3c2583aa5, HOLD; `reproduce/symm/cc/`). Instrument controls: the published Delta value
  0.4920076682 is reproduced through route B, through route A (the published recentring at m = 1) and through the
  earlier all-weight instrument; at m = 1 route B gives e_G <= 0.00068508, e_D <= 0.0031223 and e_R <= 1.1454e-24, under <!-- numcheck: ignore (source: final.log A.2b e_D=[0.0031222430 +/- 1.29e-11]; matched by value to an unrelated T2 row) -->
  the published ceilings 0.0034368, 0.0032346 and 1e-20 (route A: e_G <= 0.00133303). Must-fail controls: route A at
  m = 9 and 10, and height 17 at m = 320 (Proposition B). Planted errors, each caught: a wrong Gamma_R shift, a wrong
  coefficient degree, the phase removed, the tail rule broken. Tables 1, 2 and 3 HOLD. Wall time about 92 minutes.
- **The wall test** (seal 91bf8e4867, HOLD; `reproduce/zero/cc/`). The same engine, byte for byte, at heights 19, 35/2
  and 513/20 for m = 320 and height 20 for m = 453 (all hold), exact replays of the first run at m = 280 and of its
  m = 320 failure, must-fails at height 17 (m = 320, 453) and 35/2 (m = 453), and a planted coefficient error.
- **The rate run** (seal d4cbbd0c54, HOLD; `reproduce/zero/t2/`). The engine copy has four marked changes (bookkeeping,
  the moving cut for m >= 451, the domain guard, the status flag). 81 envelope runs, one per unit, and 19720
  per-degree rows; every degree in exactly one unit (an exact integer check); the law scored at every degree; exact
  replays of the wall test (Z1, C0), height 17 certified to fail at m = 320, the old cut x_c = 4 certified to fail at
  m = 1020, the domain guard shown to refuse, a planted coefficient error caught, and three off-end runs (m = 451, 2435,
  19483) inside their unit envelopes in every cell. Wall time about an hour.

**Independent second implementation** (first run only). A separate seat wrote its own engine from the sealed lemma and
spec: its own quadrature (a Taylor-model scheme beside the spec's upper sums) and an exact closed form for P_m. Its bound
at the budget matches the scored value to 10 significant digits at m = 1, 2, 3, 5, 8, 12, 16, 64 and 280 (height 17,
route B). It is an independent second implementation, not a blind one: the spec it worked from prints target-like
numbers (P_m to 8 digits, the thresholds, float canaries), as its report discloses. Its scope did not include table 3,
the envelopes beyond m = 64 and 280, route A or the controls. (The bound at the budget depends only on P_m; the error terms are checked by its e_L, which matches the certified e_L to the printed digits and lies under every budget.) For the rate run, an independent float recomputation from the lemma and the amendment alone (the release gate sealed in its bar) matched S0max and e_D within 0.1% (gate 1%) and P_m, p1 to 30 digits at m = 1023 and 19999. It is not rigorous and not blind: it saw the p1 values and the c-range printed in the amendment. Record: `reproduce/zero/release_checks/BLIND-T2-COMPARE.md`.

**The rate law on 2..280** is checked from the first run's balls by `tools/build_data.py` and by the release check
`reproduce/zero/release_checks/lawcheck.py` (output `lawcheck_2_280.out`: no violation, worst ratio at m = 104).

## 8. Where the method stops (statements about the method, not about the L-functions)

**Proposition B.**
(a) *Certified.* The published recentring (route A: phase kept, height 17) fails its own checks at m = 9 and m = 10 in
cell 383: at m = 9 the check D1 (S0 = 6.8705 > 1), at m = 10 the check G1 (Glow - eps_0 = -0.00044247 < 0). At m = 7
route A still passes, with e_L <= 0.62937 under a budget of 0.75. These are sufficient checks at height 17 with this
cover; their failure does not prove that no variant of the degree-2 argument extends, and [P] contains no error at
degree 2.
(b) *Certified.* With the complex-saddle lemma at height 17 the method works for every m <= 280 and fails at m = 320,
where the K-checks pass but S0 >= 1.0874 > 1 in cell 383. Degrees 281 to 319 were not run at height 17; float runs put
the change near m = 301 to 304 (not scored).
(c) *Certified.* The stop in (b) is specific to height 17: at raised heights the same engine holds at m = 320 and 453
(the wall test, table below), and the rate run holds at every m from 281 to 20000.

<!-- build_data:BEGIN wall -->

| m | height | budget | result |
|---|---|---|---|
| 320 | 17 | - | method stops: S0 >= 1.0874 > 1 |
| 320 | 35/2 | 8 | Lambda <= 0.04450252 |
| 320 | 19 | 1 | Lambda <= 0.04694422 |
| 320 | 513/20 | 1/20 | Lambda <= 0.05823734 |
| 453 | 17 | - | method stops: S0 >= 3.8651 > 1 |
| 453 | 35/2 | - | method stops: S0 >= 1.1495 > 1 |
| 453 | 20 | 1 | Lambda <= 0.03570436 |

<!-- build_data:END wall -->

## 9. Potholes (found, confirmed, noted)

- **Our earlier README was wrong on one guess.** The every-newform release (DOI 10.5281/zenodo.25314965) says in its
  symmetric-power door: "At some degree the noise should win." It does only at a fixed height (certified at m = 320,
  height 17); with the height rising it did not, up to m = 20000.
- **"Blind" was the wrong word.** An internal draft called the second implementation blind; it saw target-like numbers
  (section 7). It is described here as an independent second implementation.
- **The stop was first written as one wall.** Drafts said the method "stops between degree 281 and 321". That holds at
  height 17 only; section 8(c).
- **Lemma wording.** "Finite order" in the sealed lemma should read "order 1" (erratum in section 6); a weaker input
  than the proof uses, with no step affected.
- **Ledger flags, read.** The first run's scorecard row shows a "STALE instrument" flag: its result names the combined
  instrument hash 07720b67f8e2a47a808ec24e5eb46e8f56371c7e3b75c48f5ec297ae30bbd3fd, which is the sha256 of the sorted
  'name:sha' lines of the six pinned files (`reproduce/symm/cc/symm_sha256.txt`, the rule in `symm_engine.py`
  `instrument_sha()`), not one file hash; the six per-file hashes are the ledger pins. The wall test's row shows a
  disclosed slip: a descriptive line of its NULL item prints null-model values that disagree with the bar's; the scored
  NULL item (the refutation of a fixed ceiling by the certified holds at m = 320 and 453) is unaffected.
- **Thin control.** The first run's far-row control counts 8 rows per run, all in cell 383, the minimum its sealed rule
  allows; the other 64 far rows are vacuous. The upper bound there is a bound by proof, not by that control.
- **Exposure.** Before the first run's scored items, one envelope value at m = 64 was seen by the build seat in an
  unsaved pass; it changes no threshold or verdict and is disclosed in the sealed spec (LA.3).
- **Lemma hypothesis weaker than its proof needs.** The sealed lemma states p1 < 2 (lines 63, 172); its section 4 needs p1 < 4/3 (REFEREE-Z1). Every run enforces the stronger K7 (p1 <= 0.9333); no result is affected.
- **A column of the lemma.** The 'in sigma1' column of lemma section 7 is partly false (K_S, omega_c increase); not used (amendment A4).
- **Printed floats in the lemma.** The lemma's printed float e_R at m = 16 and 64 does not follow from its formulas (both independent seats); e_R is negligible everywhere.
- **Amendment header.** The shipped LEMMA-ZERO-amend1.md line 4 still says 'Nothing here is refereed or sealed'; it was refereed (Z2) and is pinned by the seal d4cbbd0c54.

## 10a. Position against the literature

At our dated search floor (arXiv to 2026-12-16, Zenodo to 2026-12-17, INSPIRE, Crossref, and the citers of Rodgers-Tao, Polymath15, Dobner, Andrade-Chang-Miller and Freire et al.), no de Bruijn-Newman bound below 1/2 is published for L(s, Sym^m Delta) at any m >= 2, nor a degree-aspect limit. So, at that floor, these are the first de Bruijn-Newman bounds below 1/2 for symmetric power L-functions Sym^m with m >= 2, the first below 1/2 for a cuspidal L-function of degree 3 or more that is neither automorphically induced nor of Artin type (Sym^m Delta has infinite Galois image), and the first explicit upper bounds for a family of such L-functions that fall as the degree grows (certified c_m < 2 log2(m)/m for every 2 <= m <= 20000; the limit for all m is not claimed). Decay in other directions is already published: in degree 1, Murphy (Zenodo, doi:10.5281/zenodo.23931764, v2.1.0) bounds the constant of every real primitive Dirichlet character of conductor N >= 10^8 by an explicit T(l) + b(l)/2 with l = log(N/pi), behaving like sqrt(5) log log N / log N (a decay in the conductor aspect, stated there as not kernel-checked and unrefereed); in function fields, Andrade, Chang and Miller (arXiv:1310.3477) show the Newman constant of the reduction of a cubic mod p equals log(|a_p|/(2 sqrt p)), so by Sato-Tate it tends to 0 along a sequence of primes, with constants <= 0 and fixed degree. Ours is the degree aspect at fixed level. The 2026 half-plane and RH claims (Liu and others) reach only finite-order objects (Dirichlet and Hecke characters of finite order, Dedekind zeta, Artin factors, cyclically induced forms), where de Bruijn's strip theorem would give bounds such as 0.28108; no half-plane is known for Sym^m Delta (search floor of this check: arXiv to 2026-12-16, Zenodo to 2026-12-17).

- Liu (arXiv:2610.26835, arXiv:2612.00545; unrefereed, read at abstract level) claims zero-free half-planes and RH
  for finite-order (induced, Artin-type) L-functions; with de Bruijn's strip theorem that would give bounds such as
  0.28108 for induced cubic forms. Liu does not state it, and Sym^m Delta (infinite Galois image) is not of that type.
- Our own record 10.5281/zenodo.24318337 gives 0.449938 in degree 3 for a non-cuspidal product (the cubic field of
  discriminant -23).
- Ki, Kim and Lee (Adv. Math. 222 (2009), section 6) give the qualitative template Lambda < 1/2 with one Gamma factor;
  Sym^m Delta has several, so their kernel is not ours; a referee may still call a qualitative extension routine.

## 10. What is not claimed

- Anything past m = 20000; that Lambda(Sym^m Delta) or c_m tends to 0. With this height schedule the certified check
  K7 fails near m = 85000 and the condition p1 < 4/3 that the lemma's section 4 needs near m = 10^7 (amendment A5).
- That any c_m is close to the true constant; the only lower bound is Dobner's 0. The optimal height per degree.
- Anything about the Riemann hypothesis.
- Primitivity of L(s, Sym^m Delta) in the Selberg-class sense (not sourced; conjectural for cuspidal GL(n), n >= 3).
- Symmetric powers of other forms, elliptic curves, Maass forms, Hilbert forms, nontrivial characters, Rankin-Selberg
  products.

## 11. Methods and review status

The proof, the computation specs, the instruments, the independent recomputation and the referee rounds were done by
the authors with AI assistance, under pass/fail bars sealed before each run. Internal strict referee rounds: five on the lemma, its spec and the first run (A-E, E after the run), two before the raised-height runs (Z1, Z2), none after the rate run, one on the published chain at degree d (F), one on the kernel facts of section 4 (G) and one on the release text (REL1) (all HOLD or HOLD with fixes; fixes applied). No step is kernel-checked in a proof assistant. Not yet reviewed by
a human expert.

## 12. Open doors

- **Does the heat dial of Sym^m Delta tend to 0.** Every bound up to m = 20000 sits below 2 log2(m)/m, but at this
  height schedule the method stops near m = 85000 (K7) and the lemma near m = 10^7. *Status:* open as far as our dated
  search found (2026-12-17; arXiv, Zenodo and INSPIRE, de Bruijn-Newman with symmetric power, degree, tends to zero).
  *Start here:* amendment A5 and the rate column of `data/delta_powers_c.csv`. *Ceiling:* c_m -> 0 for every m, with an
  explicit rate.
- **Where exactly does a fixed height stop.** Height 17 holds to m = 280 and fails at m = 320; floats put the change near
  301 to 304. *Status:* UNTESTED observation from this work (float estimate, not scored). *Start here:*
  `reproduce/symm/cc/symm_engine.py` at height 17 from m = 281. *Ceiling:* the exact stopping degree of the method at
  height 17.
- **Every level-one eigenform, then elliptic curves.** Newton-Thorne Theorem A covers every level-one eigenform; the
  same proof with 11 replaced by k - 1 should give its ladder; elliptic curves need conductors, bad Euler factors and
  root numbers per curve. *Status:* open as far as our dated search found (2026-12-17; arXiv and Zenodo,
  de Bruijn-Newman with symmetric power). *Start here:* G_m in section 2 with 11 replaced by k - 1. *Ceiling:* a ladder
  of bounds for every level-one form at once.
- **Products of two rungs.** Sym^a Delta x Sym^b Delta splits into rungs of the same ladder (Clebsch-Gordan); whether a
  product lemma bounds it by the largest rung, and whether that lemma needs each factor's lower bound, is open.
  *Status:* open as far as our dated search found (2026-12-17; arXiv and Zenodo, de Bruijn-Newman with Rankin-Selberg).
  *Start here:* `data/delta_powers_c.csv` and the product lemma of our degree-two release. *Ceiling:* bounds for all
  Sym^a Delta x Sym^b Delta with a + b <= 20000.

## References

- [P] Moki & Julio, One heat-flow bound for every holomorphic newform of trivial character, v1.0.1 (2026), DOI
  10.5281/zenodo.25314965. OPENED (own).
- N. G. de Bruijn, The roots of trigonometric integrals, Duke Math. J. 17 (1950) 197-226. CITED.
- P. Deligne, La conjecture de Weil. I, Publ. Math. IHES 43 (1974) 273-307. CITED.
- A. Dobner, A proof of Newman's conjecture for the extended Selberg class (earlier title: A new proof of Newman's conjecture and a generalization), arXiv:2005.05142. OPENED.
- J. Newton and J. A. Thorne, Symmetric power functoriality for holomorphic modular forms, Publ. Math. IHES 134 (2021)
  1-116, DOI 10.1007/s10240-021-00127-3. OPENED (Theorem A, pp. 1-2).
- J. Cogdell, Lectures on L-functions, converse theorems, and functoriality for GL_n (Fields Institute lecture notes), https://people.math.osu.edu/cogdell.1/fields-www.pdf (accessed 2026-12-17). OPENED (Theorem 9.1, Definition 9.1; read by a referee seat from the author's open lecture notes).
- J. Cogdell and P. Michel, On the complex moments of symmetric power L-functions at s = 1, IMRN 2004 no. 31. OPENED
  (Corollary 3.2, section 3.2.1, (1.2)).
- S. Gelbart and F. Shahidi, Boundedness of automorphic L-functions in vertical strips, JAMS 14 (2001) 79-107. OPENED
  (Corollary 2).
- R. Godement and H. Jacquet, Zeta functions of simple algebras, LNM 260 (1972). CITED.
- H. Ki, Y.-O. Kim and J. Lee, On the de Bruijn-Newman constant, Adv. Math. 222 (2009). OPENED (section 6).
- B. Liu, arXiv:2610.26835 and arXiv:2612.00545. ABSTRACT.
- P. W. Murphy, Zenodo record 23931764. ABSTRACT.
- J. Andrade, A. Chang and S. J. Miller, arXiv:1310.3477. ABSTRACT.
- Moki & Julio, debruijn-newman-degree-two, Zenodo 10.5281/zenodo.24318337 (version record). OPENED (own).
- B. Rodgers and T. Tao, The De Bruijn-Newman constant is non-negative, arXiv:1801.05914. ABSTRACT.
- D.H.J. Polymath, Effective approximation of heat flow evolution of the Riemann xi function, and a new upper bound for the de Bruijn-Newman constant, arXiv:1904.12438. ABSTRACT.
- R. Freire, C. Gonzalez-Riquelme, C. Munoz, F. Poblete, V. Salinas, Upper bounds on the de Bruijn-Newman constant for Dirichlet L-functions with primitive real-valued characters, arXiv:2610.27343. ABSTRACT.
