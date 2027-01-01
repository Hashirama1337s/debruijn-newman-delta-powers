# Ramanujan's ladder: how much heat lines up the zeros of 20,000 functions

**Ramanujan's Delta function builds a ladder of ever more complicated functions. We prove a limit on how much "warming" each of the first 20,000 rungs needs before all its zeros line up, and that limit falls below 0.0014 at the top.**

<p align="center"><a href="https://hashirama1337s.github.io/projects/debruijn-newman-delta-powers/"><img src="brand/plate-dark.svg" width="58%" alt="A shell of blue chambers winding inwards, one for each rung, twice as many in every turn, numbered from 1, closing in on a yellow disc, all inside a red ring marked 1/2"></a></p>

<p align="center"><b>How soon do the zeros of 20,000 functions fall into line?</b> The picture is drawn from this project's own numbers or equations. <a href="https://hashirama1337s.github.io/projects/debruijn-newman-delta-powers/">Open it and move it yourself</a>.</p>

[![DOI 10.5281/zenodo.25332220](brand/doi.svg)](https://doi.org/10.5281/zenodo.25332220) ![Licence: text and data CC BY 4.0, code MIT](brand/licence.svg) [![Moki & Julio lab map](brand/lab.svg)](https://github.com/Hashirama1337s)

Moki & Julio · 2026 · v1.0.1

**Read** [paper.md](paper.md) · **Data** [data/delta_powers_c.csv](data/delta_powers_c.csv) · **DOI** [10.5281/zenodo.25332220](https://doi.org/10.5281/zenodo.25332220)

## At a glance

| | |
|---|---|
| **What we found** | Every rung from 1 to 20,000 has a proved limit below the 1950 value of 1/2: 0.485 at m = 2, 0.0499 at m = 280, below 0.0014 at m = 20000. From m = 2 on, the limit is below 2 log2(m)/m. |
| **How sure we are** | Proved, with every constant certified under rules sealed before the runs. Not yet reviewed by a human expert. |
| **Still open** | Anything past m = 20000, and whether the dial tends to 0 (two outside claims of December 2026 would settle both, see below). Nothing here bears on the Riemann hypothesis. |

## In plain words

**The question.** Some functions have special points called zeros, which are like the notes an instrument plays. The Riemann hypothesis and its cousins say that all the notes lie on one line. We do not prove that here, so we ask a gentler question. If you warm the function, the way heat spreads through metal, how much warming puts every note on the line? In 1950 N. G. de Bruijn's work gave the answer 1/2 at most. How much better can we do as the functions grow?

**The analogy.** Picture a microphone above a choir. Each rung adds singers, so the chorus that pulls the notes into line gets louder. Each new singer also brings chatter: numbers we do not know, so we assume the worst. If the microphone stays put, the chatter finally drowns the chorus. Raise it a little each time the choir doubles, and the chorus stays louder.

**The surprise.** In our last release we guessed that the method would hit a wall. At a fixed height it does, by rung 320. But the wall was where we put the microphone, not the functions. Raise it as you climb, and the same method works all the way to rung 20,000.

**What nobody knew.** As far as our dated search found, nobody had published a bound below 1/2 for any rung from the second up.

**Where we are.** Proved for every rung from 1 to 20,000, with no gaps. All three sealed computations held, and an independent second program agrees with the first of them.

**Why it matters.** The dial turns a yes-or-no question into a measurement, and a measurement can be improved. Here it improves along a whole ladder of functions, in the way a simple picture predicts.

**Magic-trick line.** We never look at a single zero of any of these 20,000 functions, yet we can promise how soon all of them fall into line.

**Ceiling line.** 0 is what the Riemann hypothesis would give; we are still above it on every rung. The method meets its next wall near m = 85000, and passing it needs a change to the method, not more computing.

If you want to build on this: every bound is in [data/delta_powers_c.csv](data/delta_powers_c.csv) (one row per degree,
with its height and budget), the engine and driver of the rate run are in [reproduce/zero/t2/](reproduce/zero/t2/), the
lemma and its amendment in [reproduce/symm/cc/lemma-symm-sealed.md](reproduce/symm/cc/lemma-symm-sealed.md) and
[reproduce/zero/t2/LEMMA-ZERO-amend1.md](reproduce/zero/t2/LEMMA-ZERO-amend1.md), [REPRODUCE.md](REPRODUCE.md) says how
to rebuild everything, and the [Open doors](#open-doors) say where to go next.

![Log-log plot of the proved heat-dial bound against the power m from 1 to 20000: a blue curve at fixed height up to m = 280, a green curve with rising height from 281 to 20000, both just under the dashed curve 2 log2(m)/m; a shaded band at 281 to 319 and a vertical line at m = 320 mark where height 17 stops, with four pink diamonds past it](figures/dial_ladder.svg)

*The proved bound on the heat dial of Sym^m Delta for every m from 1 to 20000 (log-log). Blue: fixed height 17
(m = 1 to 280). Green: the height rises with m (m = 281 to 20000; height 35/2 at m = 281, 30 at m = 20000). Dashed:
2 log2(m)/m, which every bound from m = 2 on lies below. Orange: the old wall, where height 17 is certified to fail
(m = 320); degrees 281-319 were not run at height 17. Pink diamonds: four sealed points past the wall at raised heights
(m = 320 at heights 19, 35/2 and 513/20; m = 453 at height 20). The red line is de Bruijn's 1/2. Drawn by
`figures/make_figures.py` from `data/delta_powers_c.csv` and `data/headline.json`.*

## The result

**Normalisation.** Let Delta = sum tau(n) q^n, 2 cos th_p = tau(p) p^(-11/2), and for m >= 1

```math
L(s,\mathrm{Sym}^m\Delta)=\prod_p\prod_{i=0}^{m}\left(1-e^{i(m-2i)\theta_p}p^{-s}\right)^{-1},\qquad \Lambda_m(s)=G_m(s)\,L(s,\mathrm{Sym}^m\Delta)=\varepsilon_m\Lambda_m(1-s),
```

with G_m the product of Gamma_C(s + 11j/2) over j = m, m-2, ... >= 1, times Gamma_R(s + nu), nu = (m/2) mod 2, when m is
even; degree m + 1, conductor 1, eps_m = +1 or -1. Put H_t(z) = integral of e^(t u^2) Phi_m(u) e^(izu) du with
H_0(z) = Lambda_m(1/2 + iz/2). Lambda(Sym^m Delta) is the infimum of the t for which all zeros of H_t are real. In this
scale de Bruijn's bound is 1/2, the Riemann hypothesis for L(s, Sym^m Delta) is Lambda <= 0, and Dobner's theorem gives
Lambda >= 0.

**Theorem.** For every m from 1 to 20000 there is an explicit c_m with

```math
0\le\Lambda(\mathrm{Sym}^m\Delta)\le c_m=\frac{\log(1+2G_0)}{4G_0},\qquad G_0=\frac{P_m(\eta_0)-B}{2\eta_0}-\frac{2}{\eta_0^2-1}>0,
```

where P_m(eta0) is the pull of the Gamma factor at height eta0 and B is a certified error budget. For m <= 280 the
height is eta0 = 17; for 281 <= m <= 20000 it rises with m (the least quarter-step sigma1 >= log2(m+1) + 1, eta0 =
2 sigma1 - 1), with budget 6. In particular:

- **Lambda(Delta) <= 0.49201** (m = 1) (published in our earlier release; reproduced here), and the bound is strictly decreasing for m = 1 to 16;
- **c_m < 2 log2(m)/m for every m from 2 to 20000** (for m <= 16 this follows from de Bruijn's 1/2, since 2 log2(m)/m >= 1/2 there; for 281 to 20000, coverage block of `reproduce/zero/t2/runs/t2/units/T2_table.json`: m_range [281, 20000], n_degrees 19720, bad []); the largest value of c_m m / log2(m) is 1.9142343, at m = 19483;
- c_280 <= 0.04983003060 and c_20000 <= 0.00136481.

Selected degrees (the printed numbers are written by `tools/build_data.py` from the result files, which asserts that
each printed bound lies above its certified ball and below the printed law value; all 20000 rows are in
[data/delta_powers_c.csv](data/delta_powers_c.csv)):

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

**The wall was the height.** At height 17 the method stops between m = 281 and m = 320 (certified failure at 320). The
same engine and lemma at raised heights (a separate sealed test):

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

"Method stops" means that one certified check (S0 < 1: the coefficient noise must be smaller than the main term) fails;
it is a statement about the method at that height, not about the L-function.

## A correction to our earlier release

Our release [debruijn-newman-every-newform](https://github.com/Hashirama1337s/debruijn-newman-every-newform) (v1.0.1,
DOI 10.5281/zenodo.25314965) says, in its open door on symmetric powers: "At some degree the noise should win." That
sentence is true only at a fixed measuring height. At height 17 the noise does take over (certified at m = 320). When the
height rises with the degree, it did not take over at any degree we ran, up to m = 20000. The door asked for "a threshold
degree"; what we found instead is a rate. The earlier release's theorem is unaffected; that guess, read as a wall near m = 300, was wrong: raising the height moved the wall past m = 20000. Whether some degree is out of reach at every height is open; our own schedule meets check K7 near m = 85000. That README now points here.

## What we do not claim

- **Not the limit.** Nothing here proves that Lambda(Sym^m Delta) tends to 0, or that c_m does. Past m = 20000 nothing
  is claimed; the method's next walls are named in the ceiling line above.
- **Not sharp.** Each c_m is an upper bound from one far-field measurement; the only lower bound is Dobner's 0.
  A better height per degree exists (a float optimum near height 10 for small m), not claimed.
- **Not a statement about the Riemann hypothesis**, for these L-functions or any other.
- **Not a located break.** At height 17 the method works to m = 280 and fails at m = 320; degrees 281 to 319 were not
  run at height 17. The wall belongs to the method at that height, not to the functions.
- **Not every cuspidal form of degree >= 3.** Two unrefereed 2026 preprints by B. Liu (arXiv:2610.26835 and
  arXiv:2612.00545, read at abstract level) would, together with de Bruijn's strip theorem, give bounds for
  automorphically induced (finite-order) forms; Liu does not state such a bound. Sym^m Delta is not of that type
  (Delta has infinite Galois image), so those claims, true or not, say nothing here. Two wider claims of December 2026 would
  cover Sym^m Delta: see the note on recent outside proofs.
- **Not primitivity.** We do not use or claim that L(s, Sym^m Delta) is primitive in the Selberg-class sense.
- **Not other forms.** Symmetric powers of other level-one forms, of elliptic curves, Maass forms and Rankin-Selberg
  products are not covered (see Open doors).
- **Not normalisation-free.** The numbers are in the z-scale above; other conventions rescale t.

## How it was checked

**Three sealed computations**, each with its pass/fail bar hashed before the run, all HOLD:

- **Degree by degree, m = 1 to 280, height 17** ([reproduce/symm/cc/](reproduce/symm/cc/)). Table 1 (m = 1 to 16),
  table 2 (m = 17 to 280, 264 degrees in seven budget blocks), table 3 (m = 3 to 16 at a second height, 12). Instrument
  controls reproduce the published Delta value 0.4920076682 through three routes; must-fail controls show the published
  degree-2 recentring failing its own checks at m = 9 and 10 and height 17 failing at m = 320; four planted errors
  (wrong Gamma shift, wrong coefficient degree, phase removed, tail rule broken) were each caught.
- **The wall test** ([reproduce/zero/cc/](reproduce/zero/cc/)): the same engine, byte for byte, at four raised heights
  past the wall (table above), two exact replays of the first run, three must-fails at the old heights, and a planted
  coefficient error that was caught.
- **The rate run, m = 281 to 20000** ([reproduce/zero/t2/](reproduce/zero/t2/)): 81 envelope runs and 19720 per-degree
  rows, every degree certified, every degree in exactly one block (an exact integer check), the law c_m < 2 log2(m)/m
  scored at every degree; exact replays of the wall test, the old height and the old cut certified to fail, a domain
  guard shown to refuse a bad height, and three off-end runs inside their envelopes. It uses a written amendment of the
  lemma (the cut point may move right; [LEMMA-ZERO-amend1.md](reproduce/zero/t2/LEMMA-ZERO-amend1.md)), read by one internal referee round (REFEREE-Z2); a second round (Z1) read the sealed lemma at the raised heights.

The law for m = 2 to 280 is checked from the first run's balls by `tools/build_data.py` (and by the release check
`reproduce/zero/release_checks/lawcheck.py`); the largest c_m m / log2(m) there is at most 1.7502, at m = 104.

![A curve of c_m times m over log2 m, rising from about 0.9 at small m to about 1.91 at m = 20000 with a saw-tooth pattern, always below the dashed line at 2](figures/rate_ratio.svg)

*The upper value of c_m m / log2(m) for m = 2 to 20000 (log scale in m). Blue: height 17; green: height rising with m.
The dashed line is 2, the law; the dot marks the largest value, 1.9142343 at m = 19483. The saw-tooth comes from the
height steps: within one step the bound falls like 1/m. Drawn by `figures/make_figures.py` from
`data/delta_powers_c.csv`.*

**Independent second implementation.** For the first run a separate seat wrote its own engine from the sealed lemma and
spec (its own integration schemes and an exact closed form for P_m) and matched the scored bounds to 10 significant
digits at m = 1, 2, 3, 5, 8, 12, 16, 64 and 280. (The bound at the budget depends only on P_m; the error terms are checked by its e_L, which matches the certified e_L to the printed digits and lies under every budget.) It was not blind: the spec it worked from prints target-like numbers
(the table of P_m, the thresholds, float canaries), as its report discloses. For the rate run, an independent float recomputation from the lemma and the amendment alone (the release gate sealed in its bar) matched S0max and e_D within 0.1% (gate 1%) and P_m, p1 to 30 digits at m = 1023 and 19999. It is not rigorous and not blind: it saw the p1 values and the c-range printed in the amendment. Record: [reproduce/zero/release_checks/BLIND-T2-COMPARE.md](reproduce/zero/release_checks/BLIND-T2-COMPARE.md).

**Reproduce.** [REPRODUCE.md](REPRODUCE.md): `python tools/check_pins.py` checks every shipped lab file against its
pin, `python tools/build_data.py --check` rebuilds the data and every table from the result files, and
`python figures/make_figures.py` redraws the figures (seconds). Rerunning the computations themselves takes about
92 minutes (first run) and about an hour (rate run).

## Scorecard

![Scorecard: three sealed tests (degree by degree, the wall test, the rate run), all held; none failed and none was void](SCORECARD.svg)

Every pre-registered test of this release is listed with its ledger verdict in [SCORECARD.md](SCORECARD.md) (all three); the wall test and the rate run also have their own cards: [scorecards/ZERO-T1/SCORECARD.md](scorecards/ZERO-T1/SCORECARD.md) (the wall test, HOLD, with a disclosed
slip in a descriptive line) and [scorecards/ZERO-T2/SCORECARD.md](scorecards/ZERO-T2/SCORECARD.md) (the rate run,
HOLD). Three sealed tests, three held, none failed, none void.

## The longer story

The short version above leaves out details, credits and exact search dates. Here they are in full.

**The claim in full.** Ramanujan's Delta function builds a ladder of L-functions, one for each power m, of growing degree. Warm any of them with the heat equation and every zero is on one line once the dial passes a proved bound: 0.49201 for Delta itself (published in our earlier release; reproduced here), and below 2 log2(m)/m for every power m from 2 to 20000, down to below 0.0014 at m = 20000. The classical 1950 guarantee is 1/2 on every rung. Proved, with every constant certified under rules sealed before the runs; not yet reviewed by a human expert.

**The surprise.** In our previous release we wrote "At some degree the noise should win." At a fixed height it does: with
the microphone at height 17 our method works up to m = 280 and is certified to fail at m = 320. That wall was the height,
not the functions. Raised in steps as m grows, the same method, same lemma (with one amendment: the cut point may move) and nearly the same engine, works at every
m from 281 to 20000, and the bound keeps falling overall (it ticks up slightly where the height steps up), roughly like the height divided by the degree: below 2 log2(m)/m at every
m from 2 to 20000.

**What nobody knew.** As far as our dated search found (arXiv, Zenodo, INSPIRE, Crossref and the citation trails of the
closest papers, to 2026-12-17), nobody had published a de Bruijn-Newman bound below 1/2 for any symmetric power of Delta
with m >= 2; for each of them the 1950 value 1/2 stood. That search is a floor, not proof of absence. So, at that floor, these are the first de Bruijn-Newman bounds below 1/2 for symmetric power L-functions Sym^m with m >= 2, the first below 1/2 for a cuspidal L-function of degree 3 or more that is neither automorphically induced nor of Artin type (Sym^m Delta has infinite Galois image), and the first explicit upper bounds for a family of such L-functions that fall as the degree grows (certified c_m < 2 log2(m)/m for every 2 <= m <= 20000; the limit for all m is not claimed). Decay in other directions is already published: in degree 1, Murphy (Zenodo, doi:10.5281/zenodo.23931764, v2.1.0) bounds the constant of every real primitive Dirichlet character of conductor N >= 10^8 by an explicit T(l) + b(l)/2 with l = log(N/pi), behaving like sqrt(5) log log N / log N (a decay in the conductor aspect, stated there as not kernel-checked and unrefereed); in function fields, Andrade, Chang and Miller (arXiv:1310.3477) show the Newman constant of the reduction of a cubic mod p equals log(|a_p|/(2 sqrt p)), so by Sato-Tate it tends to 0 along a sequence of primes, with constants <= 0 and fixed degree. Ours is the degree aspect at fixed level.

**Where we are.** Proved for m = 1 to 20000: three computations, each under a pass/fail bar sealed (hashed) before it
ran, all three held. They cover 20000 degrees with no gap, controls that reproduce earlier runs ball for ball, controls
that must fail and did, and planted errors that were caught. An independent second implementation of the first run
agrees to 10 significant digits at nine degrees; it had seen some target-like numbers and says so. A float recomputation of the rate run at two degrees agrees within 0.1%. Internal strict
referee rounds read the lemma, its amendment, the published chain it rests on and the kernel facts, and found no step that fails; two kernel steps that were mis-justified as drafted are repaired in the text; the text fixes they asked for are in. Not
claimed: anything past m = 20000, that the dial tends to 0, or anything about the Riemann hypothesis. Not yet reviewed
by a human expert.

**Ceiling line.** 1/2 is the 1950 guarantee on every rung; 0 is what the Riemann hypothesis would give; we sit at 0.49201
for Delta and below 2 log2(m)/m up to m = 20000. The method has its own next walls: with this height schedule one
certified check (K7 in the lemma amendment) fails near m = 85000, and the condition p1 < 4/3 that the lemma's section 4 needs fails near
m = 10^7. Going past them needs a faster height rule or a new contraction step, not more computing.

## How we would take the next step

The next question is the limit: does c_m tend to 0 for all m? The rate run reuses the sealed lemma with one change (the
cut point moves right as m grows) and stops on two walls: the certified check K7 near m = 85000, and the condition p1 < 4/3 that the lemma's section 4 needs near m = 10^7 (p1 is a second derivative of the Gamma factor at the measuring height; it grows
slowly with m at this height schedule). The engine `reproduce/zero/t2/zero_engine.py`, the unit layout of
`zero_tables.py` and the amendment A1-A5 carry over unchanged. The first test: a height rule that grows a little faster
than log2(m), checked in floats for p1 and K7 up to m = 10^8, then one sealed point at m = 10^5 before any table. Open
collaboration; we only take inbound.

## People carrying these questions further

With thanks. We have not re-run this work, and it is not a review of this repository. The exact version we read is in a
[dated record](https://hashirama1337s.github.io/for-human-reviewers/outside-work-2027-01-01.md)
(1 January 2027, SHA-256 `61f950cd143c614ff9412d60aadfdf3da30921bd50d8dec6f70807cb2c6a54dd`).

- **Deep Bhattacharjee** and **Ushashi Bhattacharya** ([preprint and programs](https://github.com/anaxia-research/liouville-energy-rh)) report settings of 0.33 and 0.27 for
  the symmetric square and cube of the elliptic curve 11a1. That is a neighbour of the ladder here, which is built on Ramanujan's Delta.

**Recent outside proofs (note of 1 January 2027).** With thanks to their authors; we have checked none of these proofs. OpenAI
([paper and Lean files, 19 December 2026](https://github.com/openai/math/blob/main/lean/docs/386.md)) reports that for every
elliptic curve over Q, and for all its symmetric powers, all zeros lie on the line. The case of the curves themselves is in
Lean, and Andrew V. Sutherland's page reports that it [passed every check there](https://math.mit.edu/~drew/openai-bsd/); the symmetric powers
are in the paper only. Two wider claims are only days old: a further OpenAI release, dated 30 December 2026, with
a paper and Lean files, and an unsigned Lean project,
[constantterm/gln](https://github.com/constantterm/gln). Both state the same for every cuspidal L-function of GL(n). For the first we
found no outside check. For the second, [Sutherland's page](https://math.mit.edu/~drew/gln/) lists six of eight checks passed and two
without a verdict, and says that such checks do not show whether the formal statements mean what their names suggest. The proof of 19 December is about elliptic curves, not Ramanujan's Delta. If one of the two wider claims stands as we read it, the
setting is 0 or less for every rung of this ladder, and the bounds here are no longer needed. (This step also uses a theorem of
Newton and Thorne on the symmetric powers.)

## Open doors

- **Does the heat dial of Sym^m Delta tend to 0.** Every bound up to m = 20000 sits below 2 log2(m)/m, but at our height
  schedule the method itself stops near m = 85000 (check K7) and the lemma near m = 10^7. A proof for all m needs either a
  faster height rule or a contraction step that tolerates a larger p1. *Status:* possibly answered, not settled
  (updated 1 January 2027): if either of the two wider claims in the note on recent outside proofs stands as we read it, the setting is 0 or less
  for every m. We found no confirmation by an outside human expert for either. Our own question, whether this method reaches every m, is untouched: no answer found in our
  search of 1 January 2027. *Start here:*
  section A5 of `reproduce/zero/t2/LEMMA-ZERO-amend1.md` (the ranges of validity) and the rate column of
  `data/delta_powers_c.csv`. *Ceiling:* c_m -> 0 for every m, with an explicit rate.
- **Where exactly does a fixed height stop.** At height 17 the method holds to m = 280 and fails at m = 320; float runs
  put the change near m = 301 to 304, and the worst-case noise term is monotone only within each residue class of m.
  *Status:* UNTESTED observation from this work (float estimate, not scored). *Start here:* `reproduce/symm/cc/symm_engine.py`
  at height 17, one degree at a time from 281. *Ceiling:* the exact stopping degree of the method at height 17, a fact
  about the method, not the functions.
- **Every level-one eigenform, then elliptic curves.** Newton and Thorne proved symmetric power functoriality for every
  level-one eigenform (their Theorem A, which this release uses for Delta). The same proof with 11 replaced by k - 1 should give the
  ladder for every level-one form; elliptic curves need conductors, bad Euler factors and root numbers per curve.
  *Status:* partly answered, if the proofs stand (updated 1 January 2027): OpenAI (19 December 2026) reports that for
  every elliptic curve over Q all zeros of every symmetric power lie on the line; that part is not in their Lean
  files. Deep Bhattacharjee and Ushashi Bhattacharya report 0.33 and 0.27 for the symmetric square and cube of 11a1.
  For the other level-one forms we found only the two wider claims in the note on recent outside proofs.
  *Start here:* the Gamma factor G_m in paper.md (section 2) with 11 replaced by k - 1, and the engine's Gamma data.
  *Ceiling:* a ladder of bounds for every level-one form at once, worst case at the smallest weight.
- **Products of two rungs.** Rankin-Selberg products Sym^a Delta x Sym^b Delta split into rungs of the same ladder
  (Clebsch-Gordan), so a product lemma might bound them by the largest rung involved; whether that lemma needs each
  factor's lower bound is the first thing to check. *Status:* possibly answered, not settled (updated 1 January 2027):
  both wider claims in the note on recent outside proofs state the Riemann hypothesis for
  such products too, which would give a setting of 0 or less. We found no bound of this kind for these products in
  our search of 1 January 2027. The product lemma meant here is Theorem P of our degree-two release, a known result; we have not
  applied it to them. *Start here:* `data/delta_powers_c.csv` (the rung bounds) and the
  product lemma of our degree-two release. *Ceiling:* bounds for all Sym^a Delta x Sym^b Delta with a + b <= 20000.

## Related projects

- [debruijn-newman-every-newform](https://github.com/Hashirama1337s/debruijn-newman-every-newform): one bound for every
  holomorphic newform of trivial character, and the published chain this release runs at degree m + 1 (DOI
  [10.5281/zenodo.25314965](https://doi.org/10.5281/zenodo.25314965))
- [debruijn-newman-elliptic-curve](https://github.com/Hashirama1337s/debruijn-newman-elliptic-curve): the per-curve bound
  0.449938 for the elliptic curve 11a (DOI [10.5281/zenodo.24668062](https://doi.org/10.5281/zenodo.24668062))
- [debruijn-newman-degree-two](https://github.com/Hashirama1337s/debruijn-newman-degree-two): explicit bounds below 1/2
  in degree 2 and a product lemma for Dedekind zeta functions (DOI
  [10.5281/zenodo.23794431](https://doi.org/10.5281/zenodo.23794431))
- All projects: [the Moki & Julio lab map](https://github.com/Hashirama1337s)

## How to cite

Moki & Julio (2026). Heat-dial bounds for the symmetric powers of Ramanujan's Delta, certified below 2 log2(m)/m up to m = 20000.
Version 1.0.1. DOI: [10.5281/zenodo.25332220](https://doi.org/10.5281/zenodo.25332220) (concept DOI, always the latest version). Machine-readable: [CITATION.cff](CITATION.cff).

## Limits

- Certified for m = 1 to 20000 only. For m <= 280 the height is 17; past that the height rises with m and the bounds rest
  on the lemma amendment ([LEMMA-ZERO-amend1.md](reproduce/zero/t2/LEMMA-ZERO-amend1.md)), read by one internal referee round (REFEREE-Z2); a second round (Z1) read the sealed lemma at the raised heights.
- Inputs: Newton-Thorne (symmetric power functoriality at level 1), Cogdell-Michel (the archimedean factor),
  Gelbart-Shahidi (boundedness in vertical strips) and Cogdell's lecture notes, Theorem 9.1 (entire, functional
  equation) were opened and are quoted with locators in paper.md; Deligne's bound and Godement-Jacquet are cited, not
  opened. The consequences used (real coefficients
  with |lambda_m(n)| <= d_{m+1}(n), eps_m = +1 or -1) are derived in paper.md, section 3.
- The kernel facts (paper.md, section 4) are written out in this release for the first time and were read by one internal
  referee round.
- The signs eps_m are checked numerically for m <= 8 only; the proof does not use their values.
- No step is kernel-checked in a proof assistant. The independent seat shares the ball-arithmetic library (Arb) with the first seat. For the rate run, an independent float recomputation from the lemma and the amendment alone (the release gate sealed in its bar) matched S0max and e_D within 0.1% (gate 1%) and P_m, p1 to 30 digits at m = 1023 and 19999. It is not rigorous and not blind: it saw the p1 values and the c-range printed in the amendment.
- Shipped lab files have three lab folder names replaced by placeholders ([PATCHES.md](PATCHES.md)); the full result
  folders (about 190 MB of per-cell runs) are not shipped, only the verdicts and the per-degree tables.
- Method: the proof, the computation specs, the instruments, the independent recomputation and the referee rounds were
  done by the authors with AI assistance, under pass/fail bars sealed before each run; checked by internal strict
  referee rounds, one independent second implementation of the first run (not blind; exposure disclosed in paper.md) and a float recomputation of the rate run at two degrees (not rigorous, not blind); not yet
  reviewed by a human expert.

## License

Text, data and figures: CC BY 4.0 (LICENSE). Code: MIT (LICENSE-CODE).
