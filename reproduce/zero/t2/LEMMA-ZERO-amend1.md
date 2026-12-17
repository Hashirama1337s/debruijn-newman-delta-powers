# LEMMA-ZERO-amend1: the moving cut, the domain guard, and the staircase envelope (build seat, 2026-12-17)

Base texts (sealed, unedited): [LS] = symm/cc/lemma-symm-sealed.md (LEMMA-L-SYMM v3), [CC] = symm/cc/cc-spec-symm-sealed.md. Design: zero/proof/DESIGN-ZERO-v1.md 1.3, 2.4, 6. Referee: zero/referee/REFEREE-Z1.md.
Labels: PROVED = every step written here and checked line by line against [LS]; OUTLINE = argued, a referee must still read it. Nothing here is refereed or sealed.

## In plain words

The sealed proof cuts the integral at a fixed point x_c = 4 and handles everything to the left of the cut separately. Past m of about 500 the piece to the right of x_c = 4 grows like zeta(4)^(m+1) and swamps the bound. So the cut has to move right as m grows. Reading the proof, the cut was never required to be 2 or 4: every step only needs x_c >= 2 (and c = sigma1 - x_c >= 1, which the engine checks). This file states that, says which sealed lines it replaces, adds one refusal rule for the integration domains, and explains why the block structure of the staircase lets the sealed envelope argument run unchanged.

## A1. The cut abscissa: "x_c in {2, 4}" becomes "x_c an integer >= 2". PROVED

**Replaces** [LS] (1.3) line 39, "cut abscissa x_c in {2, 4}", and [CC] section 1 line 20, "x_c in {2, 4}".
**New text.** cut abscissa x_c an integer >= 2 (the lemma holds for every real x_c >= 2; integers keep the engine's n^(-x_c) and zeta(x_c) exact). All other requirements of (1.3) stand and are K-checks: c := sigma1 - x_c > 0 (the engine requires c >= 1, K1), sigma1 >= max(7/2, x_c) + 1 (K1), (sigma1 - max(7/2, x_c)) P >= 1 (K1).

Every place x_c enters [LS], with what it needs:

| [LS] place | use of x_c | needs | status |
|---|---|---|---|
| (1.2), line 32 | |Im (G'/G)(x + iT)| <= theta_m for x >= 2; applied on the kept domain Re >= x_c | x_c >= 2 | PROVED (monotone: a larger x_c is inside the range) |
| (1.4), line 45 | omega_far defined from x_c; omega_far(c) = omega_c because x_c + c = sigma1 | none (definition) | PROVED |
| (1.5), lines 48-51 | sum_j |psi''(x + mu_j)| bound for x = x_c + v >= 2; Gamma_R term (v^2/16)|psi''(X)| with X = (x_c + nu + v)/2 >= 1, so (v^2/16)|psi''(X)| <= (X^2/4)|psi''(X)| <= 2.41/4 <= 0.61; and v^2/((x + 9/2)(x + 11/2)) <= 1, v^2/(22 (x + 9/2)) <= v/22 for x >= v | x_c >= 2 | PROVED (each inequality only improves as x_c grows; checked line by line) |
| (1.6), line 55 | omega1_far from x_c; its linear bound from (1.5) | x_c >= 2 | PROVED (same as (1.5)) |
| (2c), lines 72-77 | expansion valid for real part >= x_c; third piece -c - r0 <= rho < -c uses Re(w0 + u) >= x_c + |rho| - |u| | none beyond (1.5) | PROVED |
| (2f), line 87 | Dirichlet series absolutely convergent on real part >= x_c | x_c > 1 | PROVED |
| section 3 (i), lines 95-97 | c1 uses omega_-(1) (needs c >= 1); K_S uses the (1.5) far form | c >= 1, x_c >= 2 | PROVED (both are K-checks / covered above) |
| section 4 tail, lines 112-119 | n^(-sigma1 - r0 - rho) <= n^(-x_c) (N0+1)^(-(c + rho)) for rho >= -c; <= n^(-x_c) on the far piece; T_c, TL_c from zeta(x_c), zeta'(x_c) | x_c > 1 | PROVED (no value of x_c is used) |
| (5b), lines 154-162 | strip range sigma in (-1/2, x_c): the Claim covers [-1/2, 3/2]; [3/2, x_c) by the Dirichlet series with Z_d = zeta(3/2)^d; log-convexity of G on [3/2, xm], xm = max(7/2, x_c); (R2) needs (sigma1 - xm) P >= 1 | x_c >= 3/2 and the K1 item | PROVED |
| (5a) | reflected range r' >= h | independent of x_c | PROVED |
| section 7, lines 196, 199, 211 | omega_far monotone in m "at fixed x_c"; T_c nondecreasing in d at fixed x_c; rule (E2) "an envelope never spans a change of (x_c, N0)" | x_c constant inside every envelope | PROVED for the T2 blocks by A4 below |

No step of [LS] uses the values 2 or 4. This confirms DESIGN-ZERO-v1 1.3 ("No step uses the values 2 or 4") item by item.

**Replaces** [LS] (1.3) line 41 and [CC] section 1 line 21 (the tail rule), **for m >= 451 only**:
  (x_c, N0) = (2, 200) for m <= 32; (4, 20000) for 33 <= m <= 450; **(max(4, ceil(log2(m+1)) - 3), 20000) for m >= 451.**
For m <= 450 the rule is the sealed one, so every sealed and T1 computation is unchanged (positive control: zero/t2/replay/REPLAY.out, Z1 and C0 EXACT).
Engine: zero_engine.tail_rule, with ceil(log2(m+1)) computed exactly as m.bit_length().
On the T2 staircase c = sigma1 - x_c lies in [21/4, 6] for 281 <= m <= 450 and in [13/4, 4] for m >= 451 (m + 1 in (2^k, 2^(k+1)] gives sigma1 in (k + 1, k + 2] and x_c = k - 2) (exact check `c >= 3` per unit in zero_tables.coverage and per degree). That is far above the K1 requirement c >= 1.

Why the switch at 450 and not at a power of 2: it is the design's rule (DESIGN-ZERO-v1 section 6 item 1). Consequence: T1 point Z2 (m = 453) ran on (4, 20000) under the sealed engine, while the copy assigns (6, 20000) to m = 453, so Z2 is not an exact replay target of the copy (Z1 and C0 are; both have m <= 450). The switch at 450 splits the sigma1 = 10 height block into two units per class (b03: 430..450 at x_c = 4; b04: 451..511 at x_c = 6); the driver treats them as separate blocks (A4).

## A2. The domain guard. PROVED (it only removes outputs)

**Adds to** [CC] 1.6 line 41 (partition of [a, b]) and 1.7 line 48 (JH(j, B) := 2^j int_{h/2}^R ... + 2 Cp(B), R = 30 from 1.3 line 30):
- Before any integral, the engine checks, for every integration family (mE1, pE1, mE, pE, pEh, fE, mW, pW, fW) with domain [a, b] = [0, c], [0, R], [h/2, R] or [c, t0]: a < b, and every width of the partition is > 0; and h/2 < R.
- If any check fails the run is REFUSED: `stopped` = "REFUSED by domain guard ...", status "REFUSED domain guard", status_ok False, and no cell, e_L, L1 or cval is produced. partition() itself also raises when b <= a (defence in depth; that exception path makes the run VOID, never a pass).

Why this is needed (REFEREE-Z1 Q0 "Latent, not reached"): for sigma1 > 59.5, h/2 = (sigma1 + 1/2)/2 > 30 = R, and the sealed partition(h/2, R) returns [h/2, R] with a negative width, so method U multiplies a negative width by a positive weight: a silent unsound (too small) JH. The guard turns that into a refusal. The bound itself is unaffected wherever the guard passes, so the guard is a pure restriction. On the T2 staircase sigma1 <= 31/2 for m <= 20000 (h/2 <= 8 < 30), so it never triggers there; its trigger is demonstrated by a planted run (BUILD-NOTES-T2.md "Guard and status plants").

## A3. The status flag. (engine bookkeeping, no lemma content)

[CC] L.2/L.5 describe refusal by omission: on a K-check fail the sealed engine writes completed = True with no results (REFEREE-Z1 Q0 "Refusal"). The copy adds `status_ok` (True only if completed, no exceptions, full cell set, D0, G1/D1 in all cells and block S, R0, radius rule, and L1, L2, cval when a budget is given, L3 when T is given) and a readable `status`. It changes no number. Verdicts must still require positive keys.

## A4. The staircase envelope: no monotonicity across a height or a cut is needed. PROVED (given [LS] section 7)

Height rule (DESIGN-ZERO-v1 2.4): sigma1(m) := q(m)/4 with q(m) the least integer such that q/4 >= log2(m+1) + 1, computed exactly as q = ((m+1)^4 - 1).bit_length() + 4 (2^(q-4) >= (m+1)^4). eta0(m) = 2 sigma1(m) - 1 = (q - 2)/2.

**Units.** A block is a maximal run of consecutive degrees on which BOTH sigma1(m) and (x_c, N0) are constant; a unit is a block crossed with a class (odd, 0 mod 4, 2 mod 4). Within a unit, [LS] section 7 applies verbatim, because its table and rules are stated at one fixed height and one fixed (x_c, N0):
- the "in m" column (same class, m <| m') at fixed sigma1 and fixed x_c gives e_G, e_D, 1/g_A, J, Jf at m_K as bounds for every m <| m_K of the unit (envelope row, rules E1, E6);
- (E2) holds by construction: a unit never spans a change of (x_c, N0), and never a change of sigma1;
- (E3) coverage: exact integer check (zero_tables.coverage): every m in [281, M_max] lies in exactly one unit, m <= m_K, same class, same q, same (x_c, N0);
- (E4) c_m is computed separately for each m from P_m (a ball at the unit's height), e_R(m) (closed forms of degree m with the envelope's per-cell balls) and the budget; no monotonicity of c_m in m is used;
- (E5) P2 uses the per-m p1.
**What is NOT used, and why it is not needed.** The "in sigma1" column of [LS] section 7 (partly false: REFEREE-Z1 erratum, K_S and omega_c increase with sigma1) and any monotonicity in x_c. Each unit has its own envelope run at its own height and cut; no bound is carried from one unit to another. Where the height steps up (m + 1 passes 2^(q/4 - 1)) or the cut moves (m + 1 passes a power of 2, or m passes 450), a new unit starts with a new envelope run. Each height step at a power of 2 for m + 1 is also a cut step, so the two kinds of edge coincide there; the only extra edge is m = 450/451.
- **Off-end control (REFEREE-Z2 fix 3).** The sealed parent spec ran D.2 (a full run at the smallest member of a block, per cell <= the envelope). The proof above does not need it; T2 keeps it as the empirical check of A4 at the new cuts: full runs at m = 451 (b04:odd, x_c 6), 2435 (b14:odd, x_c 9) and 19483 (b26:odd, x_c 12), per cell and block S UP(EG), UP(ED), UP(S0) <= envelope + 1e-30 (verdict item OFFEND). DEV at b08:odd m = 861 vs m_K = 1023: inside in every cell, largest difference -9.6e-9 (EG, cell 0).

**Per-degree checks: K1 per degree, K2-K7 at the envelope (lead decision, plan A of zero/t2_speed/SPEEDUP-ZERO.md).** As in the sealed driver (which recorded only K1 per m), the T2 driver requires, per m: the six K1 items (LO(P) > 0, UP(p1) < 2, sigma1 >= xm + 1, LO((sigma1 - xm) P) >= 1, c >= 1, eta0^2 >= 5), the domain guard, F.2 (2h(1 - UP(p1)/4) >= 1/h), F.5 (eta0 >= h), c >= 3, R0, L1, L2, L3 and the radius rule. K2-K7 are envelope-level. PROVED, item by item, inside one unit (fixed sigma1, x_c, N0, class; m <| m_K):
- K2 (sup X^2 |psi''(X)| <= 2.41 on [1, 50]) does not depend on m or the height.
- K3 (c1 <= 1; bS/2 > K_S + 1; kappa' > 0 with kappa = 1 - p1/256): c1, K_S and p1 are nondecreasing in m ([LS] section 7, row 2), so each inequality at m_K implies it at m.
- K4, K5, K6 compare closed-form remainders with the proved bounds of [LS] (1.4), (1.5) and check om_far(c) = omega_c; they are numerical sanity checks of proved inequalities, not hypotheses of the lemma. They run in every envelope.
- K7 (2 b- c >= a_far + c/22 and b-/2 - UP(p1)/2 >= 0.3 at tau = 1/2, b- = 2 - UP(p1)/2): both sides worsen as p1 grows, p1 is nondecreasing in m, a_far is constant in a class, c is constant in a unit; so K7 at m_K implies K7 at m.
- The K1 items involve P_m, which INCREASES with m (so the smallest m is the worst case): that is why K1 is checked per degree.
**Running sums (plan A).** Inside a unit G_{m'} = G_m x (new Gamma_C factors) ([LS] section 7, first line), so g (at sigma1, 3/2, 3/2 + eta0, 7/2, xm), g1(sigma1) = P_m and g2(sigma1) = p1 are carried as running sums of the engine's own per-factor terms; the Gamma_R term (even m; nu constant in a class) is added per degree. Same finite sums of the same balls in another order, so every result encloses the same real number: no lemma change. **The rows use the RUNNING ball, which is a rigorous Arb enclosure of g, P_m and p1 in its own right (each summand is an enclosure, and Arb addition encloses the sum). Soundness does not rest on the guard; the guard only detects bugs (REFEREE-Z2 section 4).** The guard compares fresh RunSums instances (built for the check), not the instance that produced the rows; the code is deterministic, so they are the same balls. Guard: at the first and last member of each unit the driver also computes the engine's direct setup() values and requires, for all seven quantities, intersecting balls, midpoints equal to 1e-60 relative, and the radius rule on both; otherwise the unit is refused (no rows). DEV (b08, b14, 784 degrees): every plan-A row (P, e_L, cval, rem0) is character-identical to the direct-setup row.

## A5. Ranges of validity at the T2 heights. PROVED (numbers are K-checks, re-checked per run)

- p1 = g2(sigma1) on the staircase: 0.58 at m = 1020, 0.66 at m = 2892 (DEV probes, balls), 0.758 at m = 10^4 (REFEREE-Z1), 0.807 at m = 19999 (DEV top slice; K7 margin 0.39). The engine's K7 needs bm/2 - UP(p1)/2 >= 0.3 at tau = 1/2, i.e. UP(p1) <= 0.9333; this fails near m = 8.5e4 (REFEREE-Z1). T2 with M_max = 20000 stays inside.
- REFEREE-Z1's correction of the design is carried: the first wall of the sealed method is K7 near m = 8.5e4, then the lemma's own p1 < 4/3 near m = 1e7; not 1e10.
- (R1)-(R7) of DESIGN-ZERO-v1 section 3 (the re-based saddle) are NOT used by T2. T2 rests on [LS] as amended by A1-A4 only.

## Status summary

| item | replaces | status |
|---|---|---|
| A1 x_c integer >= 2 | [LS] 39, [CC] 20 | PROVED (table above) |
| A1 tail rule for m >= 451 | [LS] 41, [CC] 21 | PROVED (a parameter choice inside A1) |
| A2 domain guard | adds to [CC] 1.6 (41), 1.7 (48) | PROVED (restriction only) |
| A3 status flag | adds to [CC] L.5 (317) | bookkeeping |
| A4 staircase units | applies [LS] section 7 (188-213) unit by unit; adds the cut/height edge to (E2) | PROVED given [LS] section 7 |
| A5 ranges | none | PROVED as K-checks |

For the referee: A1 is the only mathematical change. The check list is the table in A1; the claim to attack is "no step uses the values 2 or 4", especially (1.5) and the (5b) strip range at x_c up to 12 (M_max = 20000).
