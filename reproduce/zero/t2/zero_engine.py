# zero_engine.py -- ZERO-T2 build seat (2026-12-17). A COPY of the sealed symm/cc/symm_engine.py (sha bd20672c...) with ONLY the
# changes listed in zero/t2/BUILD-NOTES-T2.md "Engine diff list" (each marked "ZERO-T2 DIFF n" below):
#   DIFF 0 bookkeeping (this header, INSTRUMENT_FILES); DIFF 1 moving cut x_c in tail_rule; DIFF 2 domain guard (JH/R, partition widths);
#   DIFF 3 top-level status flag status_ok / status. Nothing else. Lemma amendment: zero/t2/LEMMA-ZERO-amend1.md.
# symm_engine.py -- SYMM build seat. Implements CC-SPEC-SYMM-v3.md sections 1-6 (both routes, both methods) in python-flint arb/acb, 256 bits.
# Definitions: ../proof/LEMMA-L-SYMM-v3.md ([LS]). Section numbers in comments refer to CC-SPEC-SYMM-v3.md.
#
# The engine E(m, eta0, x_c, N0, route, method, ...) returns one JSON-able dict (every ball as a string "[mid +/- rad]", >= 40 digits).
# Conventions (section 0): UP(x) = x.upper(), LO(x) = x.lower(); decimals enter as arb("...") strings or fmpq, never Python floats.
# Method Q: acb.integral(rel_tol 2^-80, abs_tol 2^-160). Method U: monotone upper sums on the exact dyadic node set of 1.6.
# Plant flags (section L.3): every planted / forced variant is a named entry of the dict `plants`, written into the JSON.
# Per-cell recording (L.1) and per-cell exception capture (L.2): a failed G1/D1 or an exception in one cell is recorded and the run goes on.
# No checkpoint / resume path exists. Flint objects are never pickled. All state classes are module level.
import sys, os, json, time, hashlib, traceback

from flint import arb, acb, ctx, fmpq, fmpz, arb_series

ctx.prec = 256
PREC = 256
HERE = os.path.dirname(os.path.abspath(__file__))
INSTRUMENT_FILES = ["zero_engine.py", "zero_tables.py"]      # ZERO-T2 DIFF 0 (the copy hashes itself and its driver; the verdict is sealed separately)
DIG = 40          # digits printed per ball (L.5 asks >= 30)


def instrument_sha():
    """sha256 of each instrument file present, and one combined sha256 (of the sorted 'name:sha' lines)."""
    per = {}
    for f in INSTRUMENT_FILES:
        p = os.path.join(HERE, f)
        if os.path.exists(p):
            per[f] = hashlib.sha256(open(p, "rb").read()).hexdigest()
    comb = hashlib.sha256("\n".join("%s:%s" % (k, per[k]) for k in sorted(per)).encode()).hexdigest()
    return comb, per


def versions():
    import flint, mpmath
    return {"python_flint": flint.__version__, "mpmath": mpmath.__version__, "python": sys.version.split()[0]}


def A(s):
    return arb(s)


def S(x, dig=DIG):
    if x is None:
        return None
    return x.str(dig, radius=True)


def UP(x):
    return arb(x.upper())


def LO(x):
    return arb(x.lower())


def Q_(p, q=1):
    return arb(fmpq(p, q))


TINY = A("1e-300")


def radius_ok(x):
    """section 0 radius rule. Quantities whose UP is below 1e-300 count as 0 (underflow rule for e_R and the E-terms)."""
    if x is None or not x.is_finite():
        return False
    if x.upper() < TINY:
        return True
    r = x.rad()
    am = abs(x.mid())
    if am >= A("1e-20"):
        return bool(r <= A("1e-20") * (am if am > 1 else arb(1)))
    return bool(r <= A("1e-3") * am)


# ------------------------------------------------------------------------------------------------ 1.1 Gamma data
def gamma_data(m, plants=None):
    """returns (list of mu_j as fmpq, n_R, nu). The engine and symm_theta.py (A.0) both call this function.
    plants: 'nu_force' (int) forces nu (B.4, nulls N1-N3); 'mu6' (True) replaces mu_1 = 11/2 by 6 (null N4, m odd)."""
    plants = plants or {}
    mus = [fmpq(11 * j, 2) for j in range(m, 0, -2)]
    if m % 2 == 0:
        nR = 1
        nu = (m // 2) % 2
    else:
        nR = 0
        nu = 0
    if "nu_force" in plants:
        if nR != 1:
            raise ValueError("nu_force needs m even")
        nu = int(plants["nu_force"])
    if plants.get("mu6"):
        if fmpq(11, 2) not in mus:
            raise ValueError("mu6 needs j = 1 in J_m (m odd)")
        mus = [fmpq(6) if x == fmpq(11, 2) else x for x in mus]
    return mus, nR, nu


# ------------------------------------------------------------------------------------------------ 1.6 node set
def node_set():
    s = set([fmpq(0), fmpq(64)])
    for e in range(-12, 6):
        for k in range(64):
            s.add(fmpq(2) ** e * (1 + fmpq(k, 64)) if e >= 0 else (1 + fmpq(k, 64)) / fmpq(2) ** (-e))
    return sorted(s)


NODES = node_set()


def partition(a, b):
    if not (a < b):      # ZERO-T2 DIFF 2: an interval of width <= 0 is refused, never integrated (REFEREE-Z1 latent JH bug)
        raise EngineError("partition refused: [%s, %s] has width <= 0" % (a, b))
    return [a] + [x for x in NODES if a < x < b] + [b]


# ------------------------------------------------------------------------------------------------ divisor function d_d(n), exact
def binom(n, k):
    from math import comb
    return comb(n, k)


def dd_table(N, d):
    """d_d(n) for 0 <= n <= N (index 0 unused), exact Python ints; multiplicative, d_d(p^a) = binom(a + d - 1, d - 1)."""
    spf = list(range(N + 1))
    i = 2
    while i * i <= N:
        if spf[i] == i:
            for j in range(i * i, N + 1, i):
                if spf[j] == j:
                    spf[j] = i
        i += 1
    out = [0] * (N + 1)
    if N >= 1:
        out[1] = 1
    for n in range(2, N + 1):
        x = n
        v = 1
        while x > 1:
            p = spf[x]
            a = 0
            while x % p == 0:
                x //= p
                a += 1
            v *= binom(a + d - 1, d - 1)
        out[n] = v
    return out


# ------------------------------------------------------------------------------------------------ state (module level)
class St:
    pass


class EngineError(Exception):
    pass


def tail_rule(m):
    # ZERO-T2 DIFF 1: the moving cut of DESIGN-ZERO-v1 1.3 / 6, for m > 450 only; m <= 450 is the sealed rule unchanged.
    # x_c = max(4, ceil(log2(m+1)) - 3); ceil(log2(n)) = (n - 1).bit_length() for integers n >= 1 (exact integer arithmetic).
    if m <= 32:
        return (2, 200)
    if m <= 450:
        return (4, 20000)
    return (max(4, m.bit_length() - 3), 20000)        # m.bit_length() = ((m + 1) - 1).bit_length() = ceil(log2(m + 1))


def domain_guard(st):
    """ZERO-T2 DIFF 2. Refuses (status, never a silent pass) if h/2 >= R (JH over [h/2, R]) or if any integration family's domain
    [a, b] has b <= a, or any partition width <= 0. Returns a JSON-able dict with key 'pass'."""
    bad = []
    if not (st.h / 2 < st.R):
        bad.append("h/2 = %s >= R = %s" % (st.h / 2, st.R))
    for fam in ("mE1", "pE1", "mE", "pE", "pEh", "fE", "mW", "pW", "fW"):
        a, b = fam_domain(st, fam)
        if not (a < b):
            bad.append("%s domain [%s, %s] width <= 0" % (fam, a, b))
            continue
        P = [a] + [x for x in NODES if a < x < b] + [b]
        if any(not (P[i] < P[i + 1]) for i in range(len(P) - 1)):
            bad.append("%s partition has a width <= 0" % fam)
    return {"h/2": str(st.h / 2), "R": str(st.R), "problems": bad, "pass": not bad}


def setup(m, eta0, x_c, N0, route, method, plants=None):
    plants = dict(plants or {})
    st = St()
    st.m, st.eta0, st.x_c, st.N0, st.route, st.method = m, fmpq(eta0), int(x_c), int(N0), route, method
    st.plants = plants
    if (st.x_c, st.N0) != tail_rule(m):
        st.plants["tail_rule_broken"] = True
    mus, nR, nu = gamma_data(m, plants)
    st.mus, st.nR, st.nu = mus, nR, nu
    st.d = m + 1
    st.dcoef = 2 if plants.get("dd2") else st.d       # B.5 plant: degree-2 coefficients d_2(n)
    st.pi = arb.pi()
    st.theta_m = 0 * st.pi if plants.get("theta0") else st.d * st.pi / 4
    st.LOG2 = arb(2).log()
    st.L2PI = (2 * st.pi).log()
    st.LPI = st.pi.log()
    st.muA = [arb(x) for x in mus]
    st.muC = [acb(arb(x)) for x in mus]
    st.nuA = arb(nu)
    # 1.3
    st.sigma1 = (1 + st.eta0) / 2
    st.c = st.sigma1 - st.x_c
    st.h = st.sigma1 + fmpq(1, 2)
    st.xm = max(fmpq(7, 2), fmpq(st.x_c))
    st.R = fmpq(30)
    st.L = fmpq(40)
    st.t0 = st.c + st.L
    st.LN = arb(st.N0 + 1).log()
    s1 = arb(st.sigma1)
    st.s1A = s1
    st.G0 = g(st, s1)
    st.G1 = g1(st, s1)
    st.G2 = g2(st, s1)
    st.G0C, st.G1C, st.G2C = acb(st.G0), acb(st.G1), acb(st.G2)
    st.P = st.G1
    st.p1 = st.G2
    st.UPp1 = UP(st.p1)
    st.xcA = arb(st.x_c)
    st.Gxc0 = g(st, st.xcA)
    st.Gxc1 = g1(st, st.xcA)
    st.Gxc0C, st.Gxc1C = acb(st.Gxc0), acb(st.Gxc1)
    cA = arb(st.c)
    st.cA = cA
    st.omc = om_minus(st, cA)
    st.om1c = om1_minus(st, cA)
    # 1.5
    st.a_far = Q_(1, 2) + Q_(61, 100) * st.nR
    st.q2s1 = q2(st, s1)
    st.K_S = (st.UPp1 / 2).max(UP(st.omc)).max(UP(st.omc) / cA ** 2 + st.a_far / cA + Q_(1, 44))
    st.K1_S = st.UPp1.max(UP(st.om1c) / cA).max(2 * st.a_far / cA + Q_(1, 11))
    st.c1 = (UP(st.q2s1) / 6).max(UP(om_minus(st, arb(1))))
    st.Rsq = arb(st.R) ** 2
    st.t0A = arb(st.t0)
    st.D2pre = (st.omc - st.a_far * cA - cA ** 2 / 44).exp()
    return st


# ------------------------------------------------------------------------------------------------ 1.2 real functions (arb and acb)
def g(st, x):
    """x arb or acb; returns same type."""
    cplx = isinstance(x, acb)
    v = acb(0) if cplx else arb(0)
    mus = st.muC if cplx else st.muA
    for mu in mus:
        v += st.LOG2 - (x + mu) * st.L2PI + (x + mu).lgamma()
    if st.nR:
        y = (x + st.nuA) / 2
        v += -y * st.LPI + y.lgamma()
    return v


def g1(st, x):
    cplx = isinstance(x, acb)
    v = acb(0) if cplx else arb(0)
    mus = st.muC if cplx else st.muA
    for mu in mus:
        v += (x + mu).digamma() - st.L2PI
    if st.nR:
        y = (x + st.nuA) / 2
        v += (y.digamma() - st.LPI) / 2
    return v


def g2(st, x):
    cplx = isinstance(x, acb)
    xc = x if cplx else acb(x)
    v = acb(0)
    for mu in st.muC:
        v += (xc + mu).polygamma(1)
    if st.nR:
        v += ((xc + acb(st.nuA)) / 2).polygamma(1) / 4
    return v if cplx else v.real


def q2(st, x):
    xc = acb(x)
    v = arb(0)
    for mu in st.muC:
        v += abs((xc + mu).polygamma(2).real)
    if st.nR:
        v += abs(((xc + acb(st.nuA)) / 2).polygamma(2).real) / 8
    return v


# 1.4 remainders; each accepts arb or acb t
def om_plus(st, r):
    if isinstance(r, acb):
        return st.G0C + r * st.G1C + r * r / 2 * st.G2C - g(st, st.s1A + r)
    return st.G0 + r * st.G1 + r * r / 2 * st.G2 - g(st, st.s1A + r)


def om_minus(st, t):
    if isinstance(t, acb):
        return g(st, st.s1A - t) - st.G0C + t * st.G1C - t * t / 2 * st.G2C
    return g(st, st.s1A - t) - st.G0 + t * st.G1 - t * t / 2 * st.G2


def om_far(st, t):
    x = st.xcA + t
    if isinstance(t, acb):
        return st.Gxc0C - g(st, x) + t * g1(st, x) - t * t / 2 * g2(st, x)
    return st.Gxc0 - g(st, x) + t * g1(st, x) - t * t / 2 * g2(st, x)


def om1_plus(st, r):
    if isinstance(r, acb):
        return r * st.G2C - (g1(st, st.s1A + r) - st.G1C)
    return r * st.G2 - (g1(st, st.s1A + r) - st.G1)


def om1_minus(st, t):
    if isinstance(t, acb):
        return st.G1C - t * st.G2C - g1(st, st.s1A - t)
    return st.G1 - t * st.G2 - g1(st, st.s1A - t)


def om1_far(st, t):
    x = st.xcA + t
    if isinstance(t, acb):
        return g1(st, x) - st.Gxc1C - t * g2(st, x)
    return g1(st, x) - st.Gxc1 - t * g2(st, x)


def _farpair(st, t):
    """(om_far, om1_far) sharing g1, g2 evaluations."""
    x = st.xcA + t
    G1x = g1(st, x)
    G2x = g2(st, x)
    if isinstance(t, acb):
        of = st.Gxc0C - g(st, x) + t * G1x - t * t / 2 * G2x
        o1 = G1x - st.Gxc1C - t * G2x
    else:
        of = st.Gxc0 - g(st, x) + t * G1x - t * t / 2 * G2x
        o1 = G1x - st.Gxc1 - t * G2x
    return of, o1


# 1.6 the weight families: name -> (domain key, acb function)
def W_acb(st, fam, z):
    if fam == "mE1":
        return om_minus(st, z).expm1()
    if fam == "pE1":
        return om_plus(st, z).expm1()
    if fam == "mE":
        return om_minus(st, z).exp()
    if fam in ("pE", "pEh"):
        return om_plus(st, z).exp()
    if fam == "fE":
        return om_far(st, z).exp()
    if fam == "mW":
        return om1_minus(st, z) * om_minus(st, z).exp()
    if fam == "pW":
        return om1_plus(st, z) * om_plus(st, z).exp()
    if fam == "fW":
        of, o1 = _farpair(st, z)
        return o1 * of.exp()
    raise KeyError(fam)


def fam_domain(st, fam):
    if fam in ("mE1", "mE", "mW"):
        return fmpq(0), st.c
    if fam in ("pE1", "pE", "pW"):
        return fmpq(0), st.R
    if fam == "pEh":
        return st.h / 2, st.R
    if fam in ("fE", "fW"):
        return st.c, st.t0
    raise KeyError(fam)


# ------------------------------------------------------------------------------------------------ method U precomputation (once per run)
def prep_U(st):
    """W at every right endpoint (independent of tau), exact upper values; coefficient arrays per (family, j)."""
    t_0 = time.time()
    pts = set()
    parts = {}
    for fam in ("mE1", "pE1", "mE", "pE", "pEh", "fE", "mW", "pW", "fW"):
        a, b = fam_domain(st, fam)
        parts[fam] = partition(a, b)
        pts.update(parts[fam])
    PTS = sorted(pts)
    index = {x: i for i, x in enumerate(PTS)}
    PA = [arb(x) for x in PTS]
    st.PTS, st.PA, st.index = PTS, PA, index
    # values of the remainders at the needed points
    c, R, t0 = st.c, st.R, st.t0
    omm, om1m, omp, om1p, omf, om1f = {}, {}, {}, {}, {}, {}
    for x in parts["mE"][1:]:
        xa = arb(x)
        omm[x] = om_minus(st, xa)
        om1m[x] = om1_minus(st, xa)
    for x in parts["pE"][1:]:
        xa = arb(x)
        omp[x] = om_plus(st, xa)
        om1p[x] = om1_plus(st, xa)
    for x in parts["fE"][1:]:
        omf[x], om1f[x] = _farpair(st, arb(x))
    st.om_tables = (omm, om1m, omp, om1p, omf, om1f)
    Wv = {}
    for x in omm:
        Wv[("mE1", x)] = UP(omm[x].expm1())
        Wv[("mE", x)] = UP(omm[x].exp())
        Wv[("mW", x)] = UP(om1m[x] * omm[x].exp())
    for x in omp:
        Wv[("pE1", x)] = UP(omp[x].expm1())
        Wv[("pE", x)] = UP(omp[x].exp())
        Wv[("pEh", x)] = Wv[("pE", x)]
        Wv[("pW", x)] = UP(om1p[x] * omp[x].exp())
    for x in omf:
        Wv[("fE", x)] = UP(omf[x].exp())
        Wv[("fW", x)] = UP(om1f[x] * omf[x].exp())
    # monotonicity / nonnegativity sanity of W at the nodes (information; the proof of monotonicity is [LS] (1.6))
    viol = 0
    for fam in parts:
        prev = None
        for x in parts[fam][1:]:
            w = Wv[(fam, x)]
            if w < 0:
                viol += 1
            if prev is not None and w < prev and (prev - w) > A("1e-60") * (abs(prev) + 1):
                viol += 1
            prev = w
    st.U_mono_viol = viol
    st.Ucoef = {}
    st.Uidx = {}
    for fam, P in parts.items():
        idx = [index[x] for x in P]
        st.Uidx[fam] = idx
        for j in (0, 1):
            co = []
            for i in range(len(P) - 1):
                x0, x1 = PA[idx[i]], PA[idx[i + 1]]
                v = (x1 - x0) * (x1 if j == 1 else arb(1)) * Wv[(fam, P[i + 1])]
                co.append(UP(v))
            st.Ucoef[(fam, j)] = co
    st.prepU_seconds = round(time.time() - t_0, 2)


def U_exp_table(st, B, s, need):
    """exact upper values exp(UP(-B x^2 + s LN x)) at the points with indices in `need`."""
    tab = {}
    for i in need:
        x = st.PA[i]
        E = -B * x * x
        if s == 1:
            E = E + st.LN * x
        elif s == -1:
            E = E - st.LN * x
        tab[i] = UP(UP(E).exp())
    return tab


def U_integral(st, fam, j, B, s, tab):
    """section 1.6 upper sum; tab = U_exp_table(st, B, s, ...) covering the partition of fam."""
    idx = st.Uidx[fam]
    co = st.Ucoef[(fam, j)]
    vex = None
    if s == 1:
        v = st.LN / (2 * B)
        vex = UP(UP(st.LN * st.LN / (4 * B)).exp())
        vlo, vhi = LO(v), UP(v)
    tot = arb(0)
    for i in range(len(co)):
        a_, b_ = idx[i], idx[i + 1]
        M = tab[a_].max(tab[b_])
        if s == 1:
            x0, x1 = st.PA[a_], st.PA[b_]
            if not (vhi < x0 or vlo > x1):
                M = M.max(vex)
        tot += co[i] * M
    return UP(tot)


def Q_integral(st, fam, j, B, s):
    """section 1.6 method Q: acb.integral of the holomorphic integrand; returns the real ball (imag part checked)."""
    a, b = fam_domain(st, fam)
    BC = acb(B)
    LNC = acb(st.LN)
    if s == 0:
        def f(z, an):
            e = (-BC * z * z).exp()
            return (z * e if j == 1 else e) * W_acb(st, fam, z)
    else:
        sg = 1 if s == 1 else -1
        def f(z, an):
            e = (-BC * z * z + sg * LNC * z).exp()
            return (z * e if j == 1 else e) * W_acb(st, fam, z)
    r = acb.integral(f, arb(a), arb(b), rel_tol=arb(2) ** -80, abs_tol=arb(2) ** -160)
    st.nQ += 1
    if not r.real.is_finite():
        raise EngineError("Q integral not finite: %s j=%d" % (fam, j))
    im = abs(r.imag).upper()
    if im > st.Qmaxim:
        st.Qmaxim = arb(im)
    rr = r.real.rad()
    if rr > st.Qmaxrad:
        st.Qmaxrad = arb(rr)
    return r.real


# ------------------------------------------------------------------------------------------------ 1.7 named integrals, per B
class Ints:
    """integrals at one cell: B in {'b': bm, 'h': bm/2}; cached by key."""
    def __init__(self, st, bm, method=None):
        self.st = st
        self.B = {"b": bm, "h": bm / 2}
        self.method = method or st.method
        self.cache = {}
        self.tabs = {}

    def _tab(self, Bk, s):
        key = (Bk, s)
        if key not in self.tabs:
            st = self.st
            if s == 0:
                need = range(len(st.PA))
            elif s == 1:
                need = st.Uidx["mE"]
            else:
                need = st.Uidx["pE"]
            self.tabs[key] = U_exp_table(st, self.B[Bk], s, need)
        return self.tabs[key]

    def I(self, fam, j, Bk, s=0, method=None):
        meth = method or self.method
        key = (fam, j, Bk, s, meth)
        if key not in self.cache:
            if meth == "U":
                self.cache[key] = U_integral(self.st, fam, j, self.B[Bk], s, self._tab(Bk, s))
            else:
                self.cache[key] = Q_integral(self.st, fam, j, self.B[Bk], s)
        return self.cache[key]


def Cp(st, B):
    a = B - st.UPp1 / 2
    if not (a.lower() >= A("0.3")):
        raise EngineError("Cp: LO(a) < 0.3")
    return (-a * st.Rsq).exp() / (2 * a), a


def D2(st, B, j):
    ap = B - Q_(1, 44)
    den = 2 * ap * st.t0A - st.a_far
    if not (den.lower() >= 1):
        raise EngineError("D2: LO(2 a' t0 - a_far) < 1")
    v = st.D2pre * (-ap * st.t0A ** 2 + st.a_far * st.t0A).exp() / den
    if j == 1:
        v = v * (st.t0A + 1)
    return v


def EPS(IN, j, Bk):
    st = IN.st
    B = IN.B[Bk]
    return (IN.I("mE1", j, Bk) + IN.I("pE1", j, Bk) + Cp(st, B)[0] + IN.I("fE", j, Bk) + D2(st, B, j))


def JF(IN, j):
    st = IN.st
    B = IN.B["b"]
    return IN.I("mE", j, "b") + IN.I("pE", j, "b") + Cp(st, B)[0] + IN.I("fE", j, "b") + D2(st, B, j)


def JH(IN, j):
    st = IN.st
    B = IN.B["b"]
    return (2 if j == 1 else 1) * IN.I("pEh", j, "b") + 2 * Cp(st, B)[0]


def I0(IN):
    st = IN.st
    B = IN.B["b"]
    cp, a = Cp(st, B)
    pre = arb(st.N0 + 1) ** (-arb(st.c))
    return pre * (IN.I("mE", 0, "b", 1) + IN.I("pE", 0, "b", -1) + (-a * st.Rsq).exp() / (2 * a * arb(st.R)))


def Iw(IN):
    st = IN.st
    B = IN.B["b"]
    cp, a = Cp(st, B)
    pre = arb(st.N0 + 1) ** (-arb(st.c))
    return pre * (IN.I("mW", 0, "b", 1) + IN.I("pW", 0, "b", -1) + st.UPp1 * cp)


def F0(IN):
    return IN.I("fE", 0, "b") + D2(IN.st, IN.B["b"], 0)


def Fw(IN):
    st = IN.st
    return IN.I("fW", 0, "b") + st.K1_S * D2(st, IN.B["b"], 1)


def Bd(st, B):
    return (-B * st.cA ** 2 + st.omc).exp()


# ------------------------------------------------------------------------------------------------ section 2 K-checks
_K2_CACHE = {}


def K2_scan():
    if "v" in _K2_CACHE:
        return _K2_CACHE["v"]
    worst = None
    nbad = 0
    n = 0
    cells = [(fmpq(1) + fmpq(i, 4096), fmpq(1) + fmpq(i + 1, 4096)) for i in range(4096)]
    cells += [(fmpq(2) + fmpq(i, 64), fmpq(2) + fmpq(i + 1, 64)) for i in range(48 * 64)]
    for lo, hi in cells:
        x = arb(arb((lo + hi) / 2), arb((hi - lo) / 2))
        v = x * x * abs(acb(x).polygamma(2).real)
        n += 1
        if not (v.upper() <= A("2.41")):
            nbad += 1
        if worst is None or v.upper() > worst[1]:
            worst = ((str(lo), str(hi)), arb(v.upper()))
    out = {"ncells": n, "nbad": nbad, "worst_cell": worst[0], "worst_UP": S(worst[1], 20), "pass": nbad == 0 and n == 7168}
    _K2_CACHE["v"] = out
    return out


def kchecks(st):
    K = {}
    cA = st.cA
    # K1
    k1 = {}
    k1["LO(P)>0"] = [S(st.P), bool(st.P.lower() > 0)]
    k1["UP(p1)<2"] = [S(st.p1), bool(st.p1.upper() < 2)]
    k1["sigma1>=xm+1"] = [str(st.sigma1), str(st.xm + 1), bool(st.sigma1 >= st.xm + 1)]
    v = arb(st.sigma1 - st.xm) * st.P
    k1["LO((sigma1-xm)P)>=1"] = [S(v), bool(v.lower() >= 1)]
    k1["c>=1"] = [str(st.c), bool(st.c >= 1)]
    k1["eta0^2>=5"] = [str(st.eta0 ** 2), bool(st.eta0 ** 2 >= 5)]
    K["K1"] = {"items": k1, "pass": all(x[-1] for x in k1.values())}
    # K2
    K["K2"] = K2_scan()
    # K3
    k3 = {}
    k3["UP(c1)<=1"] = [S(st.c1), bool(st.c1.upper() <= 1)]
    kappa = 1 - st.UPp1 / 256
    bS = 128 * kappa
    lhs = bS / 2 - (st.K_S + 1)
    k3["bS/2>K_S+1"] = [S(bS / 2), S(st.K_S + 1), bool(lhs.lower() > 0)]
    kp = kappa - st.K_S / 128
    k3["kappa'>0"] = [S(kp), bool(kp.lower() > 0)]
    K["K3"] = {"items": k3, "pass": all(x[-1] for x in k3.values())}
    # K4
    k4 = {}
    for rho in (fmpq(1, 4), fmpq(1), fmpq(4), fmpq(16)):
        r = arb(rho)
        a = om_plus(st, r)
        b = (st.q2s1 * r ** 3 / 6).min(st.p1 * r * r / 2)
        a1 = om1_plus(st, r)
        b1 = st.p1 * r
        k4[str(rho)] = [S(a), S(b), S(a1), S(b1), bool(a.upper() <= b.lower() and a1.upper() <= b1.lower())]
    K["K4"] = {"items": k4, "pass": all(x[-1] for x in k4.values())}
    # K5
    k5 = {}
    for dt in (1, 4, 16, 64):
        t = cA + dt
        a = om_far(st, t)
        b = st.omc + st.a_far * (t - cA) + (t * t - cA * cA) / 44
        a1 = om1_far(st, t)
        b1 = st.om1c + (2 * st.a_far / cA + Q_(1, 11)) * (t - cA)
        k5["c+%d" % dt] = [S(a), S(b), S(a1), S(b1), bool(a.upper() <= b.lower() and a1.upper() <= b1.lower())]
    K["K5"] = {"items": k5, "pass": all(x[-1] for x in k5.values())}
    # K6
    d0 = abs(om_far(st, cA) - st.omc)
    d1 = abs(om1_far(st, cA) - st.om1c)
    K["K6"] = {"items": {"om": S(d0, 10), "om1": S(d1, 10)}, "pass": bool(d0.upper() <= A("1e-60") and d1.upper() <= A("1e-60"))}
    # K7 (cell 383, th = 1/2)
    bm = 2 - st.UPp1 / 2
    l = 2 * bm * cA
    r = st.a_far + cA / 22
    v = bm / 2 - st.UPp1 / 2
    K["K7"] = {"items": {"2bm c": S(l), "a_far+c/22": S(r), "bm/2-UP(p1)/2": S(v)},
               "pass": bool(l.lower() >= r.upper() and v.lower() >= A("0.3"))}
    K["all_pass"] = all(K[k]["pass"] for k in ("K1", "K2", "K3", "K4", "K5", "K6", "K7"))
    return K


# ------------------------------------------------------------------------------------------------ 4.2 Dirichlet data
def zeta_and_deriv(x):
    s = arb_series([arb(x), arb(1)], prec=2).zeta()
    return s[0], s[1]


def dirichlet_prep(st):
    t_0 = time.time()
    N0 = st.N0
    dd = dd_table(N0, st.dcoef)
    st.dd = dd
    # D0 with the precision raise (the only place where precision may be raised)
    D0 = None
    for prec in (256, 512, 1024, 2048, 4096):
        old = ctx.prec
        ctx.prec = prec
        try:
            z, zp = zeta_and_deriv(st.x_c)
            d = st.dcoef
            Tc = z ** d
            TLc = d * (-zp) * z ** (d - 1)
            xc = st.x_c
            for n in range(1, N0 + 1):
                term = arb(dd[n]) / arb(n) ** xc
                Tc -= term
                if n >= 2:
                    TLc -= term * arb(n).log()
            ok = (Tc.lower() >= 0 and TLc.lower() >= 0 and radius_ok_strict(Tc) and radius_ok_strict(TLc))
            D0 = {"prec": prec, "T_c": S(Tc), "TL_c": S(TLc), "T_c_rad": S(arb(Tc.rad()), 5), "TL_c_rad": S(arb(TLc.rad()), 5),
                  "pass": bool(ok)}
            Tc_keep, TLc_keep = Tc, TLc
        finally:
            ctx.prec = old
        if D0["pass"]:
            break
    st.D0 = D0
    st.Tc = +Tc_keep            # rounded to the working precision outward (ball stays an enclosure)
    st.TLc = +TLc_keep
    # per-run sums arrays (n = 2..N0)
    s1 = arb(st.sigma1)
    st.wn = []
    st.wLn = []
    st.L2n = []
    for n in range(2, N0 + 1):
        if dd[n] == 0:
            continue
        Ln = arb(n).log()
        w = arb(dd[n]) * arb(n) ** (-s1)
        st.wn.append(w)
        st.wLn.append(w * Ln)
        st.L2n.append(Ln * Ln)
    st.dirprep_seconds = round(time.time() - t_0, 2)


def radius_ok_strict(x):
    """D0: radius <= 1e-20 * max(1, |mid|)."""
    if not x.is_finite():
        return False
    am = abs(x.mid())
    return bool(x.rad() <= A("1e-20") * (am if am > 1 else arb(1)))


def dsums(st, B):
    """(S_Lg, S_g, S_k) = sum_n w_n [Ln gg, gg, kk], gg = exp(Ln^2/(4B)), kk = gg^2 = exp(Ln^2/(2B))."""
    inv = 1 / (4 * B)
    sL = arb(0)
    sg = arb(0)
    sk = arb(0)
    for w, wl, l2 in zip(st.wn, st.wLn, st.L2n):
        e = (l2 * inv).exp()
        sL += wl * e
        sg += w * e
        sk += w * e * e
    return sL, sg, sk


# ------------------------------------------------------------------------------------------------ section 3 cells
def cells():
    q = (arb(2).log() / 64).exp()
    out = []
    base = arb(1) / 128
    for k in range(384):
        tl = arb((base * q ** k).lower()) if k > 0 else base
        th = arb(fmpq(1, 2)) if k == 383 else arb((base * q ** (k + 1)).upper())
        out.append((k, tl, th))
    return out


def closed_forms(st):
    """4.4 closed forms of the degree (route-independent)."""
    cf = {}
    d = st.d
    Zd = arb(3) / 2
    Zd = Zd.zeta() ** d
    g32 = g(st, arb(3) / 2)
    gs1 = st.G0
    cf["Z_d"] = Zd
    cf["Rrefl"] = (g32 - g(st, arb(3) / 2 + arb(st.eta0))).exp()
    cf["g31"] = arb(1).max((g32 - gs1).exp())
    cf["gam2"] = (g(st, arb(7) / 2) - g32).exp()
    gxm = g(st, arb(st.xm))
    cf["kaps"] = Zd * arb(1).max(1 / cf["gam2"]) * (g32.max(gxm) - gs1).exp()
    hA = arb(st.h)
    cf["P2"] = st.P.max(2 * hA * (1 - st.UPp1 / 4))
    cf["h"] = hA
    cf["one_m_p14"] = 1 - st.UPp1 / 4
    return cf


def E_terms(st, cf, tl, th, twot, EG, ED, gA, JH0, JH1, JF0, JF1):
    """4.4 / section 5: Ea1, Ea2, Eb, ER (route B formulas)."""
    pi = st.pi
    Th = st.theta_m + EG + ED
    h = cf["h"]
    pre = 1 / ((pi * tl).sqrt() * gA)
    Ea1 = cf["Z_d"] * cf["Rrefl"] * (twot * JH1 + (h / tl + st.theta_m + Th) * JH0) * pre
    Ea2 = (cf["Z_d"] * cf["g31"] * (-h * cf["P2"]).exp()
           * ((cf["P2"] / cf["one_m_p14"]) * (2 * JF0 + (2 / h) * JF1) + (st.theta_m + Th) * JF0) * pre)
    cA = st.cA
    Eb = cf["kaps"] * (twot * h + st.theta_m + Th + st.P / cf["one_m_p14"]) * (th / (2 * cA)) * (-(cA * cA) / th).exp() * pre
    ER = Ea1.max(Ea2) + Eb
    return Th, Ea1, Ea2, Eb, ER


def cell_eval(st, cf, k, tl, th):
    r = {"k": k, "tl": S(tl), "th": S(th)}
    pi = st.pi
    bm = 1 / th - st.UPp1 / 2
    betaM = 1 / tl + st.UPp1 / 2
    twot = 2 / tl
    den = 1 / (1 - st.UPp1 * th / 2)
    if st.route == "B":
        Glow = (pi / betaM).sqrt()
        m0 = arb(0)
    else:
        Glow = (pi / betaM).sqrt() * (-(st.theta_m ** 2) / (4 * bm)).exp()
        m0 = st.theta_m / (2 * bm)
    r.update(bm=S(bm), Glow=S(Glow))
    IN = Ints(st, bm)
    e0 = EPS(IN, 0, "b")
    e1 = EPS(IN, 1, "b")
    r.update(e0=S(e0), e1=S(e1))
    gm = Glow - e0
    r["Glow_minus_e0"] = S(gm)
    G1ok = bool(gm.lower() > 0)
    r["G1"] = G1ok
    r["G1_certain_fail"] = bool(gm.upper() < 0)
    out = {"r": r}
    # integrals that do not depend on G1 (recorded for the envelope / per-degree arithmetic)
    jh0, jh1 = JH(IN, 0), JH(IN, 1)
    jf0, jf1 = JF(IN, 0), JF(IN, 1)
    r.update(JH0=S(jh0), JH1=S(jh1), JF0=S(jf0), JF1=S(jf1))
    out.update(bm=bm, JH0=jh0, JH1=jh1, JF0=jf0, JF1=jf1)
    h0 = EPS(IN, 0, "h")
    h1 = EPS(IN, 1, "h")
    r.update(h0=S(h0), h1=S(h1))
    i0, iw, f0, fw, bd = I0(IN), Iw(IN), F0(IN), Fw(IN), Bd(st, bm)
    r.update(I0=S(i0), Iw=S(iw), F0=S(f0), Fw=S(fw), Bd=S(bd))
    if not G1ok:
        for key in ("EG", "main0", "main1", "tail0", "tail1", "S0", "S1", "ED", "gA", "Th", "Ea1", "Ea2", "Eb", "ER"):
            r[key] = None
        r["D1"] = None
        out.update(EG=None, ED=None, S0=None, gA=None, ER=None)
        return out
    EG = twot * (e1 + m0 * e0) / gm
    r["EG"] = S(EG)
    kap0 = 1 / (1 - e0 / Glow)
    W = twot * (h1 + m0 * h0) / Glow
    V = h0 / Glow
    sL, sg, sk = dsums(st, bm)
    main1 = den * sL + W * sk + EG * (sg + V * sk)
    main0 = sg + V * sk
    tail0 = st.Tc * (i0 + f0) / Glow
    tail1 = (den * (st.TLc * (i0 + f0) + st.Tc * (iw + fw + bd)) + (twot * m0 + EG) * st.Tc * (i0 + f0)) / Glow
    S1 = kap0 * (main1 + tail1)
    S0 = kap0 * (main0 + tail0)
    r.update(main0=S(main0), main1=S(main1), tail0=S(tail0), tail1=S(tail1), S0=S(S0), S1=S(S1))
    D1ok = bool(S0.upper() < 1)
    r["D1"] = D1ok
    r["D1_certain_fail"] = bool(S0.lower() > 1)
    out.update(EG=EG, S0=S0)
    if not D1ok:
        for key in ("ED", "gA", "Th", "Ea1", "Ea2", "Eb", "ER"):
            r[key] = None
        out.update(ED=None, gA=None, ER=None)
        return out
    ED = S1 / (1 - S0)
    gA = gm * (1 - S0) / (pi * th).sqrt()
    Th, Ea1, Ea2, Eb, ER = E_terms(st, cf, tl, th, twot, EG, ED, gA, jh0, jh1, jf0, jf1)
    r.update(ED=S(ED), gA=S(gA), Th=S(Th), Ea1=S(Ea1), Ea2=S(Ea2), Eb=S(Eb), ER=S(ER))
    out.update(ED=ED, gA=gA, ER=ER, Th=Th)
    return out


# ------------------------------------------------------------------------------------------------ section 5 block S
def block_S(st, cf):
    r = {}
    pi = st.pi
    t = arb(1) / 128
    kappa = 1 - st.UPp1 / 256
    bS = 128 * kappa
    KS = st.K_S
    kp = kappa - KS / 128
    gS = (1 + st.UPp1 / 256) ** (-arb(1) / 2)
    GlowS = (pi * t).sqrt() * gS
    m0S = arb(0)
    if st.route == "A":
        GlowS = GlowS * (-(st.theta_m ** 2) / (4 * bS)).exp()
        m0S = st.theta_m / (2 * bS)

    def ts(B):
        return (-(B - KS)).exp() / (B - KS)
    G52 = (arb(5) / 2).gamma()
    e0S = 2 * st.c1 / bS ** 2 + ts(bS)
    e1S = 2 * st.c1 * G52 / bS ** (arb(5) / 2) + ts(bS)
    hb = bS / 2
    h0S = 2 * st.c1 / hb ** 2 + ts(hb)
    h1S = 2 * st.c1 * G52 / hb ** (arb(5) / 2) + ts(hb)
    gm = GlowS - e0S
    r.update(bS=S(bS), kappa=S(kappa), kappa_p=S(kp), gS=S(gS), GlowS=S(GlowS), e0S=S(e0S), e1S=S(e1S), h0S=S(h0S), h1S=S(h1S),
             GlowS_minus_e0S=S(gm))
    G1ok = bool(gm.lower() > 0)
    r["G1"] = G1ok
    out = {"r": r, "EG": None, "ED": None, "S0": None, "gA": None, "ER": None}
    # JH at B = bS by the run's method (1.7); JF closed forms
    IN = Ints(st, bS)
    jh0, jh1 = JH(IN, 0), JH(IN, 1)
    jf0 = st.c1.exp() * (pi / (bS - KS)).sqrt()
    jf1 = st.c1.exp() / (bS - KS)
    r.update(JH0=S(jh0), JH1=S(jh1), JF0=S(jf0), JF1=S(jf1))
    out.update(JH0=jh0, JH1=jh1, JF0=jf0, JF1=jf1)
    if not G1ok:
        r["D1"] = None
        return out
    EG = 256 * (e1S + m0S * e0S) / gm
    kap0 = 1 / (1 - e0S / GlowS)
    W = 256 * (h1S + m0S * h0S) / GlowS
    V = h0S / GlowS
    den = 1 / kappa
    sL, sg, sk = dsums(st, bS)
    main1 = den * sL + W * sk + EG * (sg + V * sk)
    main0 = sg + V * sk
    cA = st.cA
    LN = st.LN
    Ex = st.c1.exp() * arb(st.N0 + 1) ** (-cA) * (LN * LN / (2 * (bS - KS))).exp()
    Gx = (-(bS - KS) * cA * cA).exp()
    spt = (pi * t).sqrt()
    IS0 = Ex * (2 / kp).sqrt() / gS
    ISw = st.K1_S * Ex * 2 * t.sqrt() / (kp * pi.sqrt() * gS)
    FS0 = Gx / (2 * (bS - KS) * cA * spt * gS)
    FSw = st.K1_S * Gx / (2 * (bS - KS) * spt * gS)
    BdS = Gx / (spt * gS)
    tail0 = st.Tc * (IS0 + FS0)
    tail1 = den * (st.TLc * (IS0 + FS0) + st.Tc * (ISw + FSw + BdS)) + (256 * m0S + EG) * st.Tc * (IS0 + FS0)
    S1 = kap0 * (main1 + tail1)
    S0 = kap0 * (main0 + tail0)
    r.update(EG=S(EG), IS0=S(IS0), ISw=S(ISw), FS0=S(FS0), FSw=S(FSw), BdS=S(BdS), main0=S(main0), main1=S(main1),
             tail0=S(tail0), tail1=S(tail1), S0=S(S0), S1=S(S1))
    D1ok = bool(S0.upper() < 1)
    r["D1"] = D1ok
    out.update(EG=EG, S0=S0)
    if not D1ok:
        return out
    ED = S1 / (1 - S0)
    gA = gm * (1 - S0) / t.sqrt() / pi.sqrt()
    Th, Ea1, Ea2, Eb, ER = E_terms(st, cf, t, t, arb(256), EG, ED, gA, jh0, jh1, jf0, jf1)
    r.update(ED=S(ED), gA=S(gA), Th=S(Th), Ea1=S(Ea1), Ea2=S(Ea2), Eb=S(Eb), ER=S(ER))
    out.update(ED=ED, gA=gA, ER=ER, Th=Th)
    return out


# ------------------------------------------------------------------------------------------------ 6.2
def pull(P, Bud, eta0):
    eta0 = arb(eta0)
    G0 = (P - Bud) / (2 * eta0) - 2 / (eta0 ** 2 - 1)
    if not (G0.lower() > 0):
        return G0, None
    cval = (1 + 2 * G0).log() / (4 * G0)
    return G0, cval


# ------------------------------------------------------------------------------------------------ the engine
def E(m, eta0, x_c, N0, route="B", method="U", plants=None, Bud=None, T=None, cell_subset=None, kchecks_only=False,
      label=None, progress=True, cell_hook=None):
    """sections 1-6 for one case. Returns a JSON-able dict. Never raises: exceptions are recorded (L.2)."""
    t_start = time.time()
    comb, per = instrument_sha()
    out = {"label": label, "inputs": {"m": m, "eta0": str(fmpq(eta0)), "x_c": x_c, "N0": N0, "route": route, "method": method,
                                     "Bud": None if Bud is None else str(Bud), "T": None if T is None else str(T),
                                     "cell_subset": cell_subset, "kchecks_only": kchecks_only},
           "plants": dict(plants or {}), "instrument_sha256": comb, "instrument_files_sha256": per, "versions": versions(),
           "precision_bits": PREC, "exceptions": []}
    out["status_ok"] = False        # ZERO-T2 DIFF 3: false on every path except a full certified pass (set at the end of E)
    out["status"] = "INCOMPLETE"
    try:
        st = setup(m, eta0, x_c, N0, route, method, plants)
    except Exception:
        out["exceptions"].append({"where": "setup", "tb": traceback.format_exc()})
        out["completed"] = False
        out["status"] = "EXCEPTION setup"
        return out
    gd = domain_guard(st)           # ZERO-T2 DIFF 2: refuse before any integral
    out["domain_guard"] = gd
    if not gd["pass"]:
        out["stopped"] = "REFUSED by domain guard: " + "; ".join(gd["problems"])
        out["status"] = "REFUSED domain guard"
        out["completed"] = True
        out["seconds"] = round(time.time() - t_start, 2)
        return out
    out["plants"] = dict(st.plants)
    out["gamma_data"] = {"mu": [str(x) for x in st.mus], "n_R": st.nR, "nu": st.nu, "d": st.d}
    out["consts"] = {"P": S(st.P), "p1": S(st.p1), "omc": S(st.omc), "om1c": S(st.om1c), "K_S": S(st.K_S), "K1_S": S(st.K1_S),
                     "c1": S(st.c1), "theta_m": S(st.theta_m), "a_far": S(st.a_far), "q2(sigma1)": S(st.q2s1),
                     "sigma1": str(st.sigma1), "c": str(st.c), "h": str(st.h), "xm": str(st.xm), "t0": str(st.t0)}
    try:
        K = kchecks(st)
    except Exception:
        out["exceptions"].append({"where": "kchecks", "tb": traceback.format_exc()})
        out["completed"] = False
        out["status"] = "EXCEPTION kchecks"
        return out
    out["K"] = K
    if kchecks_only:
        out["completed"] = True
        out["status"] = "KCHECKS ONLY (not a certification)"
        out["seconds"] = round(time.time() - t_start, 2)
        return out
    if not K["all_pass"]:
        out["stopped"] = "K-check FAIL (section 2: any FAIL stops the case)"
        out["status"] = "K-CHECK FAIL: " + ",".join(k for k in ("K1", "K2", "K3", "K4", "K5", "K6", "K7") if not K[k]["pass"])
        out["completed"] = True
        out["seconds"] = round(time.time() - t_start, 2)
        return out
    st.nQ = 0
    st.Qmaxrad = arb(0)
    st.Qmaxim = arb(0)
    if cell_hook is not None:
        cell_hook("setup", st)
    try:
        dirichlet_prep(st)
        out["D0"] = st.D0
        if method == "U":
            prep_U(st)
            out["U_prep"] = {"seconds": st.prepU_seconds, "npts": len(st.PTS), "W_node_monotonicity_violations": st.U_mono_viol}
        cf = closed_forms(st)
        out["closed_forms"] = {k: S(v) for k, v in cf.items()}
    except Exception:
        out["exceptions"].append({"where": "prep", "tb": traceback.format_exc()})
        out["completed"] = False
        out["status"] = "EXCEPTION prep"
        return out
    out["dirichlet_prep_seconds"] = st.dirprep_seconds
    C = cells()
    if cell_subset is not None:
        C = [x for x in C if x[0] in cell_subset]
    per_cell = []
    vals = {}
    times = []
    for (k, tl, th) in C:
        tc = time.time()
        try:
            if cell_hook is not None:
                cell_hook(k, st)
            if st.plants.get("force_exception_cell") == k:      # L.4 demo plant: a forced exception inside a must-fail cell
                raise EngineError("forced exception (plant force_exception_cell=%d)" % k)
            o = cell_eval(st, cf, k, tl, th)
            per_cell.append(o["r"])
            vals[k] = o
        except Exception:
            per_cell.append({"k": k, "exception": traceback.format_exc()})
            out["exceptions"].append({"where": "cell %d" % k, "tb": traceback.format_exc()})
            vals[k] = None
        dt = time.time() - tc
        if len(times) < 3:
            times.append(round(dt, 3))
            if progress:
                print("  [m=%d eta0=%s %s/%s] cell %d: %.2fs" % (m, str(fmpq(eta0)), route, method, k, dt), flush=True)
            if len(times) == 3:
                proj = (time.time() - t_start) + sum(times) / 3 * (len(C) - 3)
                out["projected_run_seconds"] = round(proj, 1)
                gf = os.environ.get("SYMM_GUARD_FILE")
                if gf and proj > 1500:      # section J mid-run guard: a single run projecting above 25 minutes
                    with open(gf, "a") as f:
                        f.write("run m=%d eta0=%s %s/%s projects %.0f s > 1500 s after 3 cells\n" % (m, str(fmpq(eta0)), route, method, proj))
    out["cells"] = per_cell
    out["first_three_cell_seconds"] = times
    out["cells_seconds"] = round(time.time() - t_start, 2)
    # block S
    bs = None
    if cell_subset is None:
        try:
            bs = block_S(st, cf)
            out["blockS"] = bs["r"]
        except Exception:
            out["blockS"] = {"exception": traceback.format_exc()}
            out["exceptions"].append({"where": "blockS", "tb": traceback.format_exc()})
    # section 6
    res = {}
    full = cell_subset is None
    allv = [vals[k] for k in vals] + ([bs] if full else [])
    G1all = all(v is not None and v["r"].get("G1") is True for v in allv)
    D1all = all(v is not None and v["r"].get("D1") is True for v in allv)
    res["G1_all_cells"] = G1all
    res["D1_all_cells"] = D1all
    res["n_cells"] = len(vals)
    res["G1_fail_cells"] = [k for k in vals if vals[k] is None or vals[k]["r"].get("G1") is not True]
    res["D1_fail_cells"] = [k for k in vals if vals[k] is None or vals[k]["r"].get("D1") is not True]
    res["blockS_G1"] = None if bs is None else bs["r"].get("G1")
    res["blockS_D1"] = None if bs is None else bs["r"].get("D1")
    if full and G1all and D1all and all(v.get("ER") is not None for v in allv):
        eG = arb(0)
        eD = arb(0)
        S0max = arb(0)
        rem0 = arb(0)
        gAmin = None
        worst = {}
        for v in allv:
            eG = eG.max(UP(v["EG"]))
            eD = eD.max(UP(v["ED"]))
            S0max = S0max.max(UP(v["S0"]))
            rem0 = rem0.max(UP(v["ER"]))
            gl = LO(v["gA"])
            gAmin = gl if gAmin is None else gAmin.min(gl)
        res.update(e_G=S(eG), e_D=S(eD), S0max=S(S0max), gAmin=S(gAmin), rem0=S(rem0))
        R0 = bool(rem0.upper() <= A("1e-9"))
        res["R0"] = R0
        if R0:
            eR = rem0 / (1 - rem0)
            eL = eG + eD + eR
            res.update(e_R=S(eR), e_L=S(eL))
            if Bud is not None:
                Bd_ = arb(Bud)
                res["L1"] = bool(eL.upper() <= Bd_.lower())
                G0, cval = pull(st.P, Bd_, st.eta0)
                res["G0"] = S(G0)
                res["L2"] = bool(G0.lower() > 0)
                res["cval"] = S(cval)
                if T is not None and cval is not None:
                    res["L3"] = bool(cval.upper() < arb(T).lower())
            G0m, cm = pull(st.P, UP(eL), st.eta0)
            res["cval_at_measured_eL_INFO"] = S(cm)
            # radius rule on the scored balls of this run
            bad = []
            for name, x in (("P", st.P), ("e_G", eG), ("e_D", eD), ("e_R", eR), ("e_L", eL)):
                if not radius_ok(x):
                    bad.append(name)
            # per-cell E-terms (ER) enter the scored e_R only through UP; under method Q the JH integrals far below acb's abs_tol 2^-160
            # come back as zero-containing balls, so the rule is applied to e_R (above), not to the per-cell E-terms.
            for v in allv:
                for name in ("EG", "ED", "S0", "gA"):
                    if not radius_ok(v[name]):
                        bad.append("%s@%s" % (name, v["r"].get("k", "S")))
            res["radius_rule_violations"] = bad
            res["radius_rule_pass"] = len(bad) == 0
    out["results"] = res
    out["Q_stats"] = {"n_integrals": st.nQ, "max_real_radius": S(st.Qmaxrad, 5), "max_abs_imag": S(st.Qmaxim, 5)} if method == "Q" else None
    out["completed"] = len(out["exceptions"]) == 0
    out["seconds"] = round(time.time() - t_start, 2)
    # ZERO-T2 DIFF 3: one positive flag. True only if every check that the scored content rests on is present and True.
    why = []
    if not out["completed"]:
        why.append("exceptions")
    if not full:
        why.append("partial cell set")
    if (out.get("D0") or {}).get("pass") is not True:
        why.append("D0")
    for key in ("G1_all_cells", "D1_all_cells", "blockS_G1", "blockS_D1", "R0", "radius_rule_pass"):
        if res.get(key) is not True:
            why.append(key)
    if Bud is not None:
        for key in ("L1", "L2"):
            if res.get(key) is not True:
                why.append(key)
        if res.get("cval") is None:
            why.append("cval")
    if T is not None and res.get("L3") is not True:
        why.append("L3")
    out["status_ok"] = not why
    out["status"] = "OK" if not why else "NOT CERTIFIED: " + ",".join(why)
    return out


# ------------------------------------------------------------------------------------------------ A.5(b) per-integral rows
ROWS_NEAR = [("EPS[0,c]", "mE1", "b", 0), ("EPS[0,R]", "pE1", "b", 0), ("EPS/2[0,c]", "mE1", "h", 0), ("EPS/2[0,R]", "pE1", "h", 0),
             ("JF[0,c]", "mE", "b", 0), ("JF[0,R]", "pE", "b", 0)]


def integral_rows(m, eta0, x_c, N0, cell_list=(0, 192, 383), plants=None):
    """A.5(b): 24 rows per cell, each integral by Q and by U (closed tails excluded). Returns JSON-able dict."""
    t_start = time.time()
    comb, per = instrument_sha()
    out = {"inputs": {"m": m, "eta0": str(fmpq(eta0)), "x_c": x_c, "N0": N0, "cells": list(cell_list)}, "plants": dict(plants or {}),
           "instrument_sha256": comb, "versions": versions(), "rows": [], "exceptions": []}
    st = setup(m, eta0, x_c, N0, "B", "U", plants)
    out["plants"] = dict(st.plants)
    st.nQ = 0
    st.Qmaxrad = arb(0)
    st.Qmaxim = arb(0)
    prep_U(st)
    spec = []
    for j in (0, 1):
        for (nm, fam, Bk, s) in ROWS_NEAR:
            spec.append(("%s j=%d" % (nm, j), fam, j, Bk, s, "near"))
    spec += [("I0[0,c]", "mE", 0, "b", 1, "near"), ("I0[0,R]", "pE", 0, "b", -1, "near"),
             ("Iw[0,c]", "mW", 0, "b", 1, "near"), ("Iw[0,R]", "pW", 0, "b", -1, "near")]
    for j in (0, 1):
        spec += [("EPS[c,t0] j=%d" % j, "fE", j, "b", 0, "far"), ("EPS/2[c,t0] j=%d" % j, "fE", j, "h", 0, "far")]
    spec += [("JH j=0", "pEh", 0, "b", 0, "far"), ("JH j=1", "pEh", 1, "b", 0, "far"),
             ("F0[c,t0]", "fE", 0, "b", 0, "far"), ("Fw[c,t0]", "fW", 0, "b", 0, "far")]
    assert len(spec) == 24
    for k, tl, th in cells():
        if k not in cell_list:
            continue
        bm = 1 / th - st.UPp1 / 2
        IN = Ints(st, bm, method="U")
        for (nm, fam, j, Bk, s, kind) in spec:
            row = {"cell": k, "row": nm, "kind": kind}
            try:
                fac = 2 if (fam == "pEh" and j == 1) else 1
                qv = fac * IN.I(fam, j, Bk, s, method="Q")
                uv = fac * IN.I(fam, j, Bk, s, method="U")
                if kind == "far" and st.plants.get("A5_farU_scale"):
                    uv = uv * arb(st.plants["A5_farU_scale"])   # plant (DEV demo): a wrong U value on every far row
                ratio = UP(uv) / UP(qv)
                band = A("1.10") if kind == "near" else A("250")
                row.update(Q=S(qv), U=S(uv), ratio_UP=S(ratio, 8), Q_positive=bool(qv.lower() > 0), dominates=bool(qv.lower() <= uv.upper()),
                           within_band=bool(uv.upper() <= band.lower() * qv.upper()))
            except Exception:
                row["exception"] = traceback.format_exc()
                out["exceptions"].append({"where": "%d %s" % (k, nm), "tb": row["exception"]})
            out["rows"].append(row)
    out["seconds"] = round(time.time() - t_start, 2)
    out["completed"] = len(out["exceptions"]) == 0
    return out


# ------------------------------------------------------------------------------------------------ small pieces used by controls
def P_only(m, eta0, plants=None):
    mus, nR, nu = gamma_data(m, plants)
    st = St()
    st.muA = [arb(x) for x in mus]
    st.muC = [acb(arb(x)) for x in mus]
    st.nR, st.nuA = nR, arb(nu)
    st.pi = arb.pi()
    st.LOG2, st.L2PI, st.LPI = arb(2).log(), (2 * st.pi).log(), st.pi.log()
    s1 = arb((1 + fmpq(eta0)) / 2)
    return g1(st, s1), g2(st, s1)


def write_json(obj, path):
    with open(path, "w") as f:
        json.dump(obj, f, indent=1)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="SYMM engine, one case (CC-SPEC-SYMM-v3 sections 1-6)")
    ap.add_argument("--m", type=int, required=True)
    ap.add_argument("--eta0", type=str, default="17")
    ap.add_argument("--xc", type=int, default=None)
    ap.add_argument("--N0", type=int, default=None)
    ap.add_argument("--route", choices=["A", "B"], default="B")
    ap.add_argument("--method", choices=["Q", "U"], default="U")
    ap.add_argument("--bud", type=str, default=None)
    ap.add_argument("--T", type=str, default=None)
    ap.add_argument("--kchecks_only", action="store_true")
    ap.add_argument("--cells", type=str, default=None, help="comma list of cells (partial run)")
    ap.add_argument("--label", type=str, default=None)
    ap.add_argument("--dev", action="store_true", help="label the run DEV (unscored)")
    ap.add_argument("--out", type=str, required=True)
    a = ap.parse_args()
    xc, N0 = tail_rule(a.m)
    xc = a.xc if a.xc is not None else xc
    N0 = a.N0 if a.N0 is not None else N0
    plants = {"DEV": True} if a.dev else {}
    cs = None if a.cells is None else [int(x) for x in a.cells.split(",")]
    o = E(a.m, fmpq(*[int(x) for x in a.eta0.split("/")]), xc, N0, a.route, a.method, plants=plants, Bud=a.bud, T=a.T,
          cell_subset=cs, kchecks_only=a.kchecks_only, label=a.label)
    write_json(o, a.out)
    r = o.get("results", {})
    print(json.dumps({"completed": o.get("completed"), "K_all": o.get("K", {}).get("all_pass"), "D0": (o.get("D0") or {}).get("pass"),
                      "G1": r.get("G1_all_cells"), "D1": r.get("D1_all_cells"), "R0": r.get("R0"), "e_G": r.get("e_G"),
                      "e_D": r.get("e_D"), "e_R": r.get("e_R"), "S0max": r.get("S0max"), "cval": r.get("cval"),
                      "seconds": o.get("seconds"), "first3": o.get("first_three_cell_seconds")}, indent=1))
