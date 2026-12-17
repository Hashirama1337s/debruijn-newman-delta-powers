# verdict_zero_t2.py -- BAR-ZERO-T2 scorer (build seat, 2026-12-17; DRAFT until the lead seals it).
# Reads only: the run JSONs under <rundir> (units/, n4/, controls/) and the two pinned T1 result files (sha checked before use).
# The block layout, the height rule, the cut rule, T(m), the pull closed form and P_m at EVERY m (prefix sums) are re-implemented HERE,
# independently of zero_tables.py / zero_engine.py (no import of either).
# Semantics (BAR-ZERO-T2 "Verdict semantics"):
#   file absent or unreadable, or any required key absent        -> FAIL
#   a run crashed (completed is not True, or exceptions != [])   -> VOID for that item (never a pass); a FAIL in the same item wins
#   overall (three values, REFEREE-Z2 fix 1): HOLD if every item is PASS; FAILED if any item is FAIL; VOID if no item is FAIL and
#   at least one is VOID. Re-run rule (sealed): only the crashed items may be re-run, with the same pins, and each re-run is logged.
# Modes: --rundir DIR (default runs/t2 next to this file) | --selftest (synthetic planted cases; exit 0 iff all scored as expected)
import sys, os, json, copy, shutil, tempfile, hashlib

from flint import arb, acb, ctx, fmpq

ctx.prec = 256
HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------------------------------------ sealed comparators (copied into the BAR)
SHA_FILES = {   # filled from the build; the lead re-pins at sealing if either file changes
    "zero_engine.py": "123aeddf090b0c43cb73d7cceef65188f252f89a5b55c1bdcf33046f026b9abf",
    "zero_tables.py": "d08a34a63090da0c69346234cca7079f772f3dcd6c3a0d31549d47e9cd802971",
}


def cell_k(c):
    # engine JSON stores the cell index as a string ("5"); normalise to int (a non-integer index raises -> VOID)
    return int(c.get("k"))
M_LO = 281
M_MAX = 20000
BUD = "6"
C_RATE = "1.92"               # rate constant: UP(c_m m / log2 m) <= C_RATE on [M_LO, M_MAX]; closed-form max 1.91423 at m = 19483
NCELLS = 384
CLASSES = ("odd", "0mod4", "2mod4")
# positive controls: exact replays of the sealed T1 runs (zero/cc/runs/t1/, sealed 91bf8e4867, HOLD)
T1_DIR = os.path.normpath(os.path.join(HERE, "..", "cc", "runs", "t1"))
T1_PINS = {"Z1": ("Z1.json", "caf1cc6ca85451e69c533da10a35ed1323b01c56067fedecbf29047fc4d51873", (320, "19", "1", "0.04695")),
           "C0": ("C0.json", "d975ce73a9767365ca59956fa4f96cc60a55c698b01473ea4ea3a7985899cc4f", (280, "17", "20", "0.04984"))}
IGNORE_TOP = {"label", "instrument_sha256", "instrument_files_sha256", "seconds", "cells_seconds", "first_three_cell_seconds",
              "projected_run_seconds", "dirichlet_prep_seconds", "versions", "status_ok", "status", "domain_guard", "item_file"}
# N1: fixed height 17 at m = 320 must fail (exact regression of sealed B.2 and of T1 N1)
N1_ARGS = (320, "17", 4, 20000)
N1_S0_383 = "[1.087457446704978383855002591913195952282 +/- 1.40e-40]"
N1_D1_FAIL = list(range(339, 384))
# NCUT: the sealed fixed cut x_c = 4 at m = 1020, staircase height 21, must fail (the moving cut is necessary)
NCUT_ARGS = (1020, "21", 4, 20000)
NCUT_CELLS = [0, 383]
# GRD: the domain guard must refuse when h/2 >= R = 30 (eta0 = 120: sigma1 = 121/2, h/2 = 61/2)
GRD_ARGS = (2, "120")
# N4: planted coefficients d_2(n) on the envelope of one unit; contrast with the honest envelope of the same unit
N4_UNIT = "b08:0mod4"
N4_UP = "0.02"
# OFFEND (D.2 analogue, REFEREE-Z2 fix 3): full engine run at the SMALLEST member of each listed unit; per cell and block S,
# UP(EG), UP(ED), UP(S0) <= UP(same quantity in the unit's envelope) + OFFEND_TOL
OFFEND_UNITS = ("b04:odd", "b14:odd", "b26:odd")      # m = 451 (x_c 6), 2435 (x_c 9), 19483 (x_c 12)
OFFEND_TOL = "1e-30"
# KLAW (CONSISTENCY CHECK, not a prediction: the leading term d_d(2) 2^-sigma1 = 2^-K by construction, REFEREE-Z1 item 5): S0max of each envelope within +/- KLAW_TOL of f(K), K = sigma1 - log2(m_K + 1), f piecewise linear through
# DESIGN-ZERO-v1 1.1 (FLOAT, m = 320..3000): (1, 0.78), (1.25, 0.62), (1.5, 0.49)
KLAW_PTS = [("1", "0.78"), ("1.25", "0.62"), ("1.5", "0.49")]
KLAW_TOL = "0.04"
# NULL (theory-free): power law through the certified T1 HOLD values Z1 (320, 0.0469442116) and Z2 (453, 0.0357043529)
NULL_PTS = ((320, "0.0469442116"), (453, "0.0357043529"))
NULL_FRAC = "0.95"


# ------------------------------------------------------------------------------------------------ independent re-implementations
def q_of(m):
    return ((m + 1) ** 4 - 1).bit_length() + 4


def eta0_of(m):
    return fmpq(q_of(m) - 2, 2)


def tail_of(m):
    if m <= 32:
        return (2, 200)
    if m <= 450:
        return (4, 20000)
    b = m.bit_length()          # = ceil(log2(m + 1))
    return (max(4, b - 3), 20000)


def klass(m):
    return "odd" if m % 2 else ("0mod4" if m % 4 == 0 else "2mod4")


def units_of(mmax, mlo=M_LO):
    out = {}
    bi = -1
    prev = None
    for m in range(mlo, mmax + 1):
        key = (q_of(m), tail_of(m))
        if key != prev:
            bi += 1
            prev = key
        name = "b%02d:%s" % (bi, klass(m))
        u = out.setdefault(name, {"name": name, "q": key[0], "eta0": str(fmpq(key[0] - 2, 2)), "x_c": key[1][0], "N0": key[1][1],
                                  "class": klass(m), "members": []})
        u["members"].append(m)
    for u in out.values():
        u["mK"] = max(u["members"])
    return out


def T_of(m):
    return 2 * arb(m).log() / (arb(2).log() * m)


def pull(P, bud, eta0):
    e = arb(fmpq(eta0) if not isinstance(eta0, str) else q(eta0))
    G0 = (arb(P) - A(bud)) / (2 * e) - 2 / (e ** 2 - 1)
    if not (G0.lower() > 0):
        return G0, None
    return G0, (1 + 2 * G0).log() / (4 * G0)


def P_of(m, eta0):
    """P_m(eta0) = sum_{j in J_m} [psi(sigma1 + 11 j/2) - log 2 pi] + n_R (1/2)[psi((sigma1 + nu)/2) - log pi]  ([LS] section 6)."""
    s1 = arb((1 + fmpq(eta0)) / 2)
    L2PI = (2 * arb.pi()).log()
    v = arb(0)
    for j in range(m, 0, -2):
        v += (s1 + arb(fmpq(11 * j, 2))).digamma() - L2PI
    if m % 2 == 0:
        nu = (m // 2) % 2
        v += (((s1 + nu) / 2).digamma() - arb.pi().log()) / 2
    return v


def P_unit(members, eta0):
    """P_m for the members of one unit (one class, one height), by prefix sums over j: P_{m'} = P_m + the new j terms. Yields (m, P_m)."""
    s1 = arb((1 + fmpq(eta0)) / 2)
    L2PI = (2 * arb.pi()).log()
    v, top = arb(0), None
    for m in members:
        lo = (m % 2) if top is None else top + 2
        for j in range(max(lo, 1) if m % 2 else max(lo, 2), m + 1, 2):
            v += (s1 + arb(fmpq(11 * j, 2))).digamma() - L2PI
        top = m
        out = v
        if m % 2 == 0:
            nu = (m // 2) % 2
            out = v + (((s1 + nu) / 2).digamma() - arb.pi().log()) / 2
        yield m, out


def q(s):
    p = [int(x) for x in str(s).split("/")]
    return fmpq(p[0], p[1] if len(p) > 1 else 1)


def A(s):
    s = str(s)
    return arb(q(s)) if "/" in s else arb(s)


def UPb(x):
    return arb(arb(x).upper())


def LOb(x):
    return arb(arb(x).lower())


def lt(x, y):
    return bool(arb(x).upper() < arb(y).lower())


def radius_ok(s):
    if s is None:
        return False
    x = arb(s)
    if not x.is_finite():
        return False
    if x.upper() < arb("1e-300"):
        return True
    am = abs(x.mid())
    if am >= arb("1e-20"):
        return bool(x.rad() <= arb("1e-20") * (am if am > 1 else arb(1)))
    return bool(x.rad() <= arb("1e-3") * am)


def walk(a, b, path, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            p = path + (k,)
            if len(p) == 1 and k in IGNORE_TOP:
                continue
            if p == ("U_prep", "seconds"):
                continue
            if k not in a or k not in b:
                out.append("%s only in %s" % ("/".join(map(str, p)), "replay" if k in a else "sealed"))
                continue
            walk(a[k], b[k], p, out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append("%s length %d != %d" % ("/".join(map(str, path)), len(a), len(b)))
            return
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, path + (i,), out)
    elif a != b:
        out.append("%s: %r != %r" % ("/".join(map(str, path)), a, b))


def klaw_f(K):
    pts = [(A(k), A(v)) for k, v in KLAW_PTS]
    if K.upper() < pts[0][0].lower() or K.lower() > pts[-1][0].upper():
        return None
    for (k0, v0), (k1, v1) in zip(pts, pts[1:]):
        if not (K.lower() > k1.upper()):
            return v0 + (v1 - v0) * (K - k0) / (k1 - k0)
    return None


class Missing(Exception):
    pass


def need(d, *path):
    x = d
    for p in path:
        if not isinstance(x, dict) or p not in x or x[p] is None:
            raise Missing("/".join(str(t) for t in path))
        x = x[p]
    return x


def crashed(d):
    return d.get("completed") is not True or d.get("exceptions") != []


# ------------------------------------------------------------------------------------------------ scorer
class Scorer:
    def __init__(self, rundir, mmax=M_MAX, n4_unit=N4_UNIT, sha_files=None, c_rate=C_RATE, t1_dir=T1_DIR, t1_pins=None, quiet=False,
                 null_frac=NULL_FRAC, offend_units=OFFEND_UNITS):
        self.rundir, self.mmax, self.n4_unit, self.quiet = rundir, mmax, n4_unit, quiet
        self.offend_units = offend_units
        self.sha_files = SHA_FILES if sha_files is None else sha_files
        self.c_rate = c_rate
        self.null_frac = null_frac
        self.t1_dir = t1_dir
        self.t1_pins = T1_PINS if t1_pins is None else t1_pins
        self.items = {}
        self.units = units_of(mmax)
        self.env = {}
        self.env_void = set()
        self.cvals = {}
        self.rate = None

    def put(self, item, status, detail):
        self.items[item] = (status, detail)
        if not self.quiet:
            print("%-6s %-5s %s" % (item, status, detail), flush=True)

    def load(self, rel):
        p = os.path.join(self.rundir, rel)
        if not os.path.exists(p):
            return None, "file absent: %s" % rel
        try:
            return json.load(open(p)), None
        except Exception as ex:
            return None, "unreadable JSON %s: %r" % (rel, ex)

    def sha_ok(self, d):
        per = d.get("instrument_files_sha256") or {}
        return [("file sha %s %r" % (k, per.get(k))) for k, v in self.sha_files.items() if per.get(k) != v]

    @staticmethod
    def envname(u):
        return "ENV_%s_m%05d.json" % (u["name"].replace(":", "_"), u["mK"])

    @staticmethod
    def pdname(u):
        return "PD_%s.json" % u["name"].replace(":", "_")

    # --------------------------------------------------------------- controls
    def replay(self, item):
        fn, sha, (m, eta0, bud, T) = self.t1_pins[item]
        d, err = self.load(os.path.join("controls", item + "R.json"))
        name = item + "R"
        if d is None:
            return self.put(name, "FAIL", err)
        if crashed(d):
            return self.put(name, "VOID", "crash")
        p = os.path.join(self.t1_dir, fn)
        if not os.path.exists(p) or hashlib.sha256(open(p, "rb").read()).hexdigest() != sha:
            return self.put(name, "FAIL", "pinned T1 file %s absent or sha differs" % fn)
        f = self.sha_ok(d)
        inp = d.get("inputs") or {}
        want = {"m": m, "eta0": eta0, "x_c": 4, "N0": 20000, "Bud": bud, "T": T, "cell_subset": None, "kchecks_only": False}
        f += ["input %s=%r" % (k, inp.get(k, "<absent>")) for k in want if inp.get(k, "<absent>") != want[k]]
        if d.get("plants") != {}:
            f.append("plants %r" % d.get("plants"))
        if d.get("status_ok") is not True:
            f.append("status_ok %r" % d.get("status_ok", "<absent>"))
        diffs = []
        walk(d, json.load(open(p)), (), diffs)
        if diffs:
            f.append("%d differences vs sealed T1 %s, first: %s" % (len(diffs), fn, diffs[0]))
        self.put(name, "FAIL" if f else "PASS", "; ".join(f) if f else "EXACT replay of sealed T1 %s (every ball, every cell); status_ok True" % fn)

    def mustfail(self, name, args, cells, plants, exact=None):
        m, eta0, xc, N0 = args
        d, err = self.load(os.path.join("controls", name + ".json"))
        if d is None:
            return self.put(name, "FAIL", err)
        if crashed(d):
            return self.put(name, "VOID", "crash: a must-fail that crashes is VOID, never 'failed as expected'")
        f = self.sha_ok(d)
        inp = d.get("inputs") or {}
        want = {"m": m, "eta0": eta0, "x_c": xc, "N0": N0, "route": "B", "method": "U", "cell_subset": None, "kchecks_only": False}
        f += ["input %s=%r" % (k, inp.get(k, "<absent>")) for k in want if inp.get(k, "<absent>") != want[k]]
        if d.get("plants") != plants:
            f.append("plants %r != %r" % (d.get("plants"), plants))
        if (d.get("K") or {}).get("all_pass") is not True:
            f.append("K all_pass %r (the fail must come from D1, not a K-stop)" % (d.get("K") or {}).get("all_pass"))
        if d.get("status_ok") is not False:
            f.append("status_ok %r (must be False)" % d.get("status_ok", "<absent>"))
        r = d.get("results") or {}
        if r.get("D1_all_cells") is not False:
            f.append("D1_all_cells %r (must be False)" % r.get("D1_all_cells", "<absent>"))
        for k in ("e_L", "cval", "L1"):
            if k in r:
                f.append("results carries %s" % k)
        S0 = {cell_k(c): c.get("S0") for c in d.get("cells", [])}
        shown = []
        for k in cells:
            s = S0.get(k)
            if s is None:
                f.append("S0 absent at cell %d" % k)
            elif not (arb(s).lower() > 1):
                f.append("LO(S0) at cell %d = %s not > 1" % (k, LOb(s).str(8)))
            else:
                shown.append("cell %d LO(S0)=%s" % (k, LOb(s).str(8)))
        if exact:
            f += exact(d, S0)
        self.put(name, "FAIL" if f else "PASS", "; ".join(f) if f else "certified fail: " + ", ".join(shown))

    def n1_exact(self, d, S0):
        f = []
        if S0.get(383) != N1_S0_383:
            f.append("cell 383 S0 %r != sealed B.2 ball" % S0.get(383))
        r = d.get("results") or {}
        if r.get("D1_fail_cells") != N1_D1_FAIL:
            f.append("D1_fail_cells differ from 339..383")
        if r.get("blockS_D1") is not True:
            f.append("block S D1 %r" % r.get("blockS_D1"))
        return f

    def grd(self):
        d, err = self.load(os.path.join("controls", "GRD.json"))
        if d is None:
            return self.put("GRD", "FAIL", err)
        if crashed(d):
            return self.put("GRD", "VOID", "crash (the guard must refuse by status, not by exception)")
        f = self.sha_ok(d)
        inp = d.get("inputs") or {}
        if (inp.get("m"), inp.get("eta0")) != GRD_ARGS:
            f.append("inputs %r" % ((inp.get("m"), inp.get("eta0")),))
        if not str(d.get("stopped", "")).startswith("REFUSED by domain guard"):
            f.append("stopped %r" % d.get("stopped", "<absent>"))
        if d.get("status_ok") is not False:
            f.append("status_ok %r" % d.get("status_ok", "<absent>"))
        if (d.get("domain_guard") or {}).get("pass") is not False:
            f.append("domain_guard pass %r" % (d.get("domain_guard") or {}).get("pass", "<absent>"))
        if d.get("cells") or d.get("results"):
            f.append("a refused run produced cells or results")
        self.put("GRD", "FAIL" if f else "PASS", "; ".join(f) if f else "guard refused h/2 >= R: %s" % d.get("stopped"))

    def n4(self):
        u = self.units.get(self.n4_unit)
        if u is None:
            return self.put("N4", "FAIL", "unit %s not in layout" % self.n4_unit)
        d, err = self.load(os.path.join("n4", self.envname(u)))
        if d is None:
            return self.put("N4", "FAIL", err)
        if crashed(d):
            return self.put("N4", "VOID", "crash")
        f = self.sha_ok(d)
        if d.get("plants") != {"dd2": True}:
            f.append("plants %r != {'dd2': True}" % d.get("plants"))
        if (d.get("K") or {}).get("all_pass") is not True:
            f.append("K all_pass not True")
        s = (d.get("results") or {}).get("S0max")
        if s is None:
            f.append("missing key results/S0max")
        elif not lt(s, A(N4_UP)):
            f.append("planted UP(S0max)=%s not < %s: the instrument does not see the coefficient degree" % (UPb(s).str(8), N4_UP))
        hon = self.env.get(self.n4_unit)
        hs = None if hon is None else (hon.get("results") or {}).get("S0max")
        if not f and hs is None:
            return self.put("N4", "VOID", "honest envelope of %s unavailable: the contrast has no content" % self.n4_unit)
        if not f and not (LOb(hs) >= UPb(A(N4_UP))):
            f.append("honest LO(S0max)=%s not >= %s: the control could not fail" % (LOb(hs).str(8), N4_UP))
        self.put("N4", "FAIL" if f else "PASS", "; ".join(f) if f else "planted UP(S0max)=%s < %s <= honest LO(S0max)=%s (%s)" % (
            UPb(s).str(6), N4_UP, LOb(hs).str(6), self.n4_unit))

    def offend(self):
        f, voids, shown = [], [], []
        tol = A(OFFEND_TOL)
        for name in self.offend_units:
            u = self.units.get(name)
            if u is None:
                f.append("%s not in layout" % name)
                continue
            m0 = u["members"][0]
            d, err = self.load(os.path.join("controls", "OFF_%s_m%05d.json" % (name.replace(":", "_"), m0)))
            if d is None:
                f.append(err)
                continue
            if crashed(d):
                voids.append(name)
                continue
            env = self.env.get(name)
            if env is None:
                voids.append(name + " (envelope unavailable)")
                continue
            g = self.sha_ok(d)
            if d.get("plants") != {}:
                g.append("plants %r" % d.get("plants"))
            inp = d.get("inputs") or {}
            want = {"m": m0, "eta0": u["eta0"], "x_c": u["x_c"], "N0": u["N0"], "route": "B", "method": "U", "cell_subset": None,
                    "kchecks_only": False}
            g += ["input %s=%r" % (k, inp.get(k, "<absent>")) for k in want if inp.get(k, "<absent>") != want[k]]
            if (d.get("K") or {}).get("all_pass") is not True:
                g.append("K all_pass")
            if d.get("status_ok") is not True:
                g.append("status_ok %r" % d.get("status_ok", "<absent>"))
            oc = {cell_k(c): c for c in d.get("cells") or []}
            ec = {cell_k(c): c for c in env.get("cells") or []}
            if sorted(oc) != list(range(NCELLS)) or sorted(ec) != list(range(NCELLS)):
                g.append("cells != 0..383")
            pairs = [(k, oc.get(k), ec.get(k)) for k in range(NCELLS)] + [("S", d.get("blockS"), env.get("blockS"))]
            worst = None
            for k, a, b in pairs:
                for key in ("EG", "ED", "S0"):
                    x, y = need(a or {}, key), need(b or {}, key)
                    gap = UPb(x) - UPb(y)
                    if worst is None or gap.upper() > worst[0].upper():
                        worst = (gap, k, key)
                    if not (UPb(x) <= LOb(UPb(y) + tol)):
                        g.append("cell %s %s: off-end UP %s > envelope UP %s" % (k, key, UPb(x).str(8), UPb(y).str(8)))
            f += ["%s: %s" % (name, x) for x in g[:4]]
            if not g:
                shown.append("%s m=%d vs m_K=%d: max UP(off)-UP(env) = %s (%s %s)" % (name, m0, u["mK"], worst[0].str(4), worst[2], worst[1]))
        st = "FAIL" if f else ("VOID" if voids else "PASS")
        self.put("OFFEND", st, "; ".join(f[:8]) if f else ("crashed/unavailable: %s" % ", ".join(voids) if voids else
                 "off-end runs inside their envelopes, every cell and block S: " + "; ".join(shown)))

    # --------------------------------------------------------------- envelopes, points, coverage
    def envs(self):
        f, voids = [], []
        for name, u in self.units.items():
            d, err = self.load(os.path.join("units", self.envname(u)))
            if d is None:
                f.append(err)
                continue
            if crashed(d):
                voids.append(name)
                self.env_void.add(name)
                continue
            self.env[name] = d
            g = self.sha_ok(d)
            if d.get("plants") != {}:
                g.append("plants %r" % d.get("plants"))
            inp = d.get("inputs") or {}
            want = {"m": u["mK"], "eta0": u["eta0"], "x_c": u["x_c"], "N0": u["N0"], "route": "B", "method": "U", "cell_subset": None,
                    "kchecks_only": False}
            g += ["input %s=%r" % (k, inp.get(k, "<absent>")) for k in want if inp.get(k, "<absent>") != want[k]]
            if d.get("status_ok") is not True:
                g.append("status_ok %r (%s)" % (d.get("status_ok", "<absent>"), d.get("status")))
            if (d.get("domain_guard") or {}).get("pass") is not True:
                g.append("domain_guard")
            K = d.get("K") or {}
            g += ["%s absent" % k for k in ("K1", "K2", "K3", "K4", "K5", "K6", "K7") if k not in K]
            if K.get("all_pass") is not True:
                g.append("K all_pass")
            if (d.get("D0") or {}).get("pass") is not True:
                g.append("D0")
            if [cell_k(c) for c in d.get("cells") or []] != list(range(NCELLS)):
                g.append("cells != 0..383")
            r = d.get("results") or {}
            for k in ("G1_all_cells", "D1_all_cells", "blockS_G1", "blockS_D1", "R0", "radius_rule_pass"):
                if r.get(k) is not True:
                    g.append("%s=%r" % (k, r.get(k, "<absent>")))
            for k in ("e_G", "e_D", "S0max"):
                if not radius_ok(r.get(k)):
                    g.append("radius/absent %s" % k)
            f += ["%s: %s" % (name, x) for x in g]
        st = "FAIL" if f else ("VOID" if voids else "PASS")
        self.put("ENV", st, "; ".join(f[:8]) + (" (+%d more)" % (len(f) - 8) if len(f) > 8 else "") if f else
                 ("crashed envelopes: %s" % ", ".join(voids) if voids else "%d envelopes: every flag true, inputs = layout, plants {}" % len(self.units)))

    def points(self):
        f, voids, seen = [], [], {}
        worst = None
        rate = None
        for name, u in self.units.items():
            d, err = self.load(os.path.join("units", self.pdname(u)))
            if d is None:
                f.append(err)
                continue
            if crashed(d) or name in self.env_void:
                voids.append(name)
                for m in u["members"]:
                    seen[m] = seen.get(m, 0) + 1
                continue          # a crashed unit (or its crashed envelope) is VOID: none of its rows is read as a pass
            f += ["%s: %s" % (name, x) for x in self.sha_ok(d)]
            if d.get("plants") != {}:
                f.append("%s: plants %r" % (name, d.get("plants")))
            if d.get("members") != u["members"]:
                f.append("%s: members differ from the verdict's layout" % name)
            if (d.get("rs_guard") or {}).get("pass") is not True:
                f.append("%s: running-sum guard (direct engine values at both unit ends) not passed" % name)
            env = self.env.get(name)
            rows = d.get("degrees") or {}
            for m in u["members"]:
                seen[m] = seen.get(m, 0) + 1
                r = rows.get(str(m))
                if r is None:
                    f.append("m=%d: row absent" % m)
                    continue
                g = []
                try:
                    for k in ("status_ok", "K1", "guard", "R0", "L1", "L2", "L3", "F2", "F5", "c>=3", "radius_ok"):
                        if need(r, k) is not True:
                            g.append("%s=%r" % (k, r[k]))
                    if need(r, "eta0") != str(eta0_of(m)) or need(r, "x_c") != tail_of(m)[0] or need(r, "N0") != tail_of(m)[1]:
                        g.append("height/cut differ from the verdict's rule")
                    if need(r, "env_mK") != u["mK"] or need(r, "Bud") != BUD:
                        g.append("envelope or budget reference")
                    if env is None:
                        g.append("envelope absent")
                    else:
                        er = env["results"]
                        eL = UPb(need(er, "e_G")) + UPb(need(er, "e_D")) + arb(need(r, "e_R"))
                        if not eL.overlaps(arb(need(r, "e_L"))):
                            g.append("e_L does not equal UP(e_G env) + UP(e_D env) + e_R")
                        if not (UPb(eL) <= LOb(A(BUD))):
                            g.append("UP(e_L)=%s > Bud" % UPb(eL).str(8))
                    G0, cv = pull(need(r, "P"), BUD, eta0_of(m))
                    ce = arb(need(r, "cval"))
                    T = T_of(m)
                    if cv is None:
                        g.append("recomputed G0 not > 0")
                    else:
                        if not cv.overlaps(ce):
                            g.append("recomputed cval does not meet the row's cval")
                        if not (lt(cv, T) and lt(ce, T)):
                            g.append("UP(cval)=%s not < T(m)=%s" % (UPb(ce).str(10), LOb(T).str(10)))
                        self.cvals[m] = cv
                        rt = UPb(cv) * m * arb(2).log() / arb(m).log()
                        if rate is None or rt > rate[0]:
                            rate = (rt, m)
                        marg = T / cv
                        if worst is None or marg.upper() < worst[0].upper():
                            worst = (marg, m)
                except Missing as ex:
                    g.append("missing key %s" % ex)
                f += ["m=%d: %s" % (m, x) for x in g]
            # independent P_m at EVERY member, from the verdict's own prefix sums (a missing or differing P is a FAIL)
            for m, Pv in P_unit(u["members"], eta0_of(u["members"][0])):
                r = rows.get(str(m)) or {}
                if r.get("P") is None:
                    f.append("m=%d: P absent" % m)
                elif not Pv.overlaps(arb(r["P"])):
                    f.append("m=%d: P differs from the verdict's own P_m" % m)
        self.rate = rate
        st = "FAIL" if f else ("VOID" if voids else "PASS")
        self.put("PTS", st, "; ".join(f[:8]) + (" (+%d more)" % (len(f) - 8) if len(f) > 8 else "") if f else
                 ("crashed units: %s" % ", ".join(voids) if voids else "%d degrees %d..%d: every row certified, c_m < T(m) = 2 log2(m)/m; smallest T/c = %s at m=%d" % (
                     len(seen), M_LO, self.mmax, worst[0].str(6) if worst else "-", worst[1] if worst else -1)))
        bad = [m for m in range(M_LO, self.mmax + 1) if seen.get(m) != 1] + [m for m in seen if not (M_LO <= m <= self.mmax)]
        self.put("COV", "FAIL" if bad else "PASS", ("degrees not covered exactly once: %s" % bad[:20]) if bad else
                 "every m in [%d, %d] in exactly one unit (%d units, the verdict's own layout)" % (M_LO, self.mmax, len(self.units)))

    def rate_item(self):
        pts = self.items.get("PTS", ("",))[0]
        if pts == "VOID":
            return self.put("RATE", "VOID", "PTS VOID: follows PTS (re-run rule)")
        if pts != "PASS" or self.rate is None:
            return self.put("RATE", "FAIL", "PTS not PASS: no certified c_m to bound")
        if self.c_rate == "PIN_AT_SEAL":
            return self.put("RATE", "FAIL", "C_RATE not pinned")
        rt, m = self.rate
        ok = lt(rt, A(self.c_rate)) or bool(rt.upper() <= A(self.c_rate).lower())
        self.put("RATE", "PASS" if ok else "FAIL", "max_m UP(c_m) m/log2(m) = %s at m=%d %s C_RATE=%s" % (rt.str(8), m, "<=" if ok else ">", self.c_rate))

    def klaw(self):
        f, info = [], []
        for name, d in self.env.items():
            u = self.units[name]
            K = arb(fmpq(u["q"], 4)) - arb(u["mK"] + 1).log() / arb(2).log()
            fK = klaw_f(K)
            s = (d.get("results") or {}).get("S0max")
            if fK is None or s is None:
                f.append("%s K=%s outside the K table or S0max absent" % (name, K.str(5)))
                continue
            lo, hi = fK - A(KLAW_TOL), fK + A(KLAW_TOL)
            if not (LOb(s) >= UPb(lo) and UPb(s) <= LOb(hi)):
                f.append("%s S0max %s outside f(K=%s) +/- %s = [%s, %s]" % (name, arb(s).str(6), K.str(5), KLAW_TOL, lo.str(5), hi.str(5)))
            else:
                info.append("%s %s" % (name.split(":")[0], arb(s).str(4)))
        missing = [n for n in self.units if n not in self.env and n not in self.env_void]
        if missing:
            f.append("%d envelopes unavailable" % len(missing))
        if not f and self.env_void:
            return self.put("KLAW", "VOID", "crashed envelopes: %s" % ", ".join(sorted(self.env_void)))
        self.put("KLAW", "FAIL" if f else "PASS", "CONSISTENCY CHECK (K-law far in m; leading term 2^-K by construction): " + ("; ".join(f[:6]) if f else "all %d envelopes within +/- %s of f(K)" % (len(self.env), KLAW_TOL)))

    def null(self):
        (m1, c1), (m2, c2) = NULL_PTS
        alpha = (A(c1) / A(c2)).log() / (arb(m2) / arb(m1)).log()
        M = self.mmax
        cn = A(c2) * (arb(m2) / arb(M)) ** alpha
        cm = self.cvals.get(M)
        if self.items.get("PTS", ("",))[0] == "VOID":
            return self.put("NULL", "VOID", "PTS VOID: follows PTS (re-run rule)")
        if self.items.get("PTS", ("",))[0] != "PASS" or cm is None:
            return self.put("NULL", "FAIL", "PTS not PASS: the null is not refuted")
        ok = lt(cm, A(self.null_frac) * cn)
        self.put("NULL", "PASS" if ok else "FAIL", "theory-free power law (alpha=%s through T1 Z1, Z2) predicts c_%d = %s; certified c_%d = %s: %s. "
                 "Given PTS, this gap is a closed-form consequence of the staircase (c ~ eta0/m), not separate evidence." % (
                     alpha.str(4), M, cn.str(6), M, cm.str(6), "below %s x null: REFUTED" % self.null_frac if ok else "NOT refuted"))

    def run(self):
        steps = [("Z1R", lambda: self.replay("Z1")), ("C0R", lambda: self.replay("C0")),
                 ("N1", lambda: self.mustfail("N1", N1_ARGS, [383], {}, exact=self.n1_exact)),
                 ("NCUT", lambda: self.mustfail("NCUT", NCUT_ARGS, NCUT_CELLS, {"tail_rule_broken": True})),
                 ("GRD", self.grd), ("ENV", self.envs), ("N4", self.n4), ("OFFEND", self.offend), ("PTS", self.points), ("RATE", self.rate_item),
                 ("KLAW", self.klaw), ("NULL", self.null)]
        for name, fn in steps:
            try:
                fn()
            except Exception:
                import traceback
                self.put(name, "VOID", "scorer exception (crash = VOID): " + traceback.format_exc().splitlines()[-1])
                if name == "PTS":
                    self.put("COV", "VOID", "PTS crashed")
                    self.rate = None
        return self.overall()

    def overall(self):
        groups = {"CONTROLS (Z1R, C0R, N1, NCUT, GRD, N4, OFFEND)": ["Z1R", "C0R", "N1", "NCUT", "GRD", "N4", "OFFEND"],
                  "POINTS (ENV, PTS, COV, RATE)": ["ENV", "PTS", "COV", "RATE"], "CONSISTENCY CHECKS (KLAW, NULL)": ["KLAW", "NULL"]}
        fails = [k for k, v in self.items.items() if v[0] == "FAIL"]
        voids = [k for k, v in self.items.items() if v[0] == "VOID"]
        ov = "FAILED" if fails else ("VOID" if voids else "HOLD")
        if not self.quiet:
            for g, ks in groups.items():
                sts = [self.items.get(k, ("MISSING",))[0] for k in ks]
                print("%-42s %s" % (g, "PASS" if all(s == "PASS" for s in sts) else "NOT PASS (" + ", ".join(
                    "%s %s" % (k, s) for k, s in zip(ks, sts) if s != "PASS") + ")"))
            print("BAR-ZERO-T2 OVERALL: %s%s" % (ov, "" if ov == "HOLD" else " (FAIL: %s; VOID: %s%s)" % (
                ", ".join(fails) or "none", ", ".join(voids) or "none",
                "; re-run rule: only the VOID items, same pins, logged" if ov == "VOID" else "")))
        return ov, {k: v[0] for k, v in self.items.items()}


# ------------------------------------------------------------------------------------------------ selftest (synthetic, planted)
ST_MMAX = 330
ST_SHA = {"zero_engine.py": "e" * 64, "zero_tables.py": "t" * 64}
ST_OFFEND = ("b00:odd", "b01:odd")


def _env_syn(u, plants=None, s0=None):
    if s0 is None:
        K = arb(fmpq(u["q"], 4)) - arb(u["mK"] + 1).log() / arb(2).log()
        s0 = "[%s +/- 1e-30]" % klaw_f(K).str(20, radius=False)
    return {"inputs": {"m": u["mK"], "eta0": u["eta0"], "x_c": u["x_c"], "N0": u["N0"], "route": "B", "method": "U", "Bud": None, "T": None,
                       "cell_subset": None, "kchecks_only": False},
            "plants": dict(plants or {}), "instrument_files_sha256": dict(ST_SHA), "exceptions": [], "completed": True, "status_ok": True,
            "status": "OK", "domain_guard": {"pass": True}, "K": dict({k: {"pass": True} for k in ("K1", "K2", "K3", "K4", "K5", "K6", "K7")}, all_pass=True),
            "D0": {"pass": True}, "cells": [{"k": str(k), "S0": s0, "EG": "[1.8 +/- 1e-40]", "ED": "[1.7 +/- 1e-40]"} for k in range(NCELLS)],
            "blockS": {"S0": s0, "D1": True, "EG": "[1.8 +/- 1e-40]", "ED": "[1.7 +/- 1e-40]"},
            "results": {"G1_all_cells": True, "D1_all_cells": True, "blockS_G1": True, "blockS_D1": True, "R0": True, "radius_rule_pass": True,
                        "e_G": "[0.002 +/- 1e-43]", "e_D": "[3.8 +/- 1e-40]", "S0max": s0}}


def _pd_syn(u, Pcache):
    rows = {}
    for m in u["members"]:
        P = Pcache[m]
        G0, cv = pull(P, BUD, eta0_of(m))
        eR = arb("1e-1000")
        eL = UPb(arb("[0.002 +/- 1e-43]")) + UPb(arb("[3.8 +/- 1e-40]")) + eR
        rows[str(m)] = {"m": m, "eta0": str(eta0_of(m)), "x_c": tail_of(m)[0], "N0": tail_of(m)[1], "P": P.str(40, radius=True),
                        "status_ok": True, "K1": True, "guard": True, "R0": True, "L1": True, "L2": True, "L3": True, "F2": True, "F5": True,
                        "c>=3": True, "radius_ok": True, "env_mK": u["mK"], "Bud": BUD, "e_R": eR.str(30, radius=True),
                        "e_L": eL.str(40, radius=True), "cval": cv.str(40, radius=True)}
    return {"members": list(u["members"]), "plants": {}, "rs_guard": {"pass": True}, "instrument_files_sha256": dict(ST_SHA), "exceptions": [], "completed": True,
            "degrees": rows}


def _mustfail_syn(args, cells_hi, plants, s383=None, d1fail=None):
    m, eta0, xc, N0 = args
    cells = [{"k": str(k), "S0": (s383 if (k == 383 and s383) else ("[1.5 +/- 1e-40]" if k in cells_hi else "[0.9 +/- 1e-40]"))} for k in range(NCELLS)]
    return {"inputs": {"m": m, "eta0": eta0, "x_c": xc, "N0": N0, "route": "B", "method": "U", "Bud": None, "T": None, "cell_subset": None,
                       "kchecks_only": False}, "plants": dict(plants), "instrument_files_sha256": dict(ST_SHA), "exceptions": [], "completed": True,
            "status_ok": False, "K": {"all_pass": True}, "cells": cells,
            "results": {"D1_all_cells": False, "D1_fail_cells": d1fail if d1fail is not None else list(cells_hi), "blockS_D1": True}}


def _syn_set(tmp_t1):
    units = units_of(ST_MMAX)
    Pc = {m: P_of(m, eta0_of(m)) for m in range(M_LO, ST_MMAX + 1)}
    S = {}
    for name, u in units.items():
        S["units/" + Scorer.envname(u)] = _env_syn(u)
        S["units/" + Scorer.pdname(u)] = _pd_syn(u, Pc)
    for name in ST_OFFEND:
        u = units[name]
        o = _env_syn(u)
        o["inputs"]["m"] = u["members"][0]
        for c in o["cells"] + [o["blockS"]]:
            c.update(EG="[1.79 +/- 1e-40]", ED="[1.69 +/- 1e-40]", S0="[0.5 +/- 1e-40]")
        S["controls/OFF_%s_m%05d.json" % (name.replace(":", "_"), u["members"][0])] = o
    n4u = units["b01:0mod4"]
    S["n4/" + Scorer.envname(n4u)] = _env_syn(n4u, {"dd2": True}, "[0.003 +/- 1e-40]")
    # replays: synthetic "sealed" T1 files in tmp_t1, replay = identical content + status keys
    pins = {}
    for item, (m, eta0, bud, T) in (("Z1", (320, "19", "1", "0.04695")), ("C0", (280, "17", "20", "0.04984"))):
        sealed = {"inputs": {"m": m, "eta0": eta0, "x_c": 4, "N0": 20000, "route": "B", "method": "U", "Bud": bud, "T": T, "cell_subset": None,
                             "kchecks_only": False}, "plants": {}, "exceptions": [], "completed": True, "results": {"e_L": "[0.7 +/- 1e-40]"},
                  "cells": [{"k": k, "S0": "[0.4 +/- 1e-40]"} for k in range(3)]}
        raw = json.dumps(sealed).encode()
        open(os.path.join(tmp_t1, item + ".json"), "wb").write(raw)
        pins[item] = (item + ".json", hashlib.sha256(raw).hexdigest(), (m, eta0, bud, T))
        rep = copy.deepcopy(sealed)
        rep.update(status_ok=True, status="OK", instrument_files_sha256=dict(ST_SHA), label="REPLAY")
        S["controls/%sR.json" % item] = rep
    S["controls/N1.json"] = _mustfail_syn(N1_ARGS, list(range(339, 384)), {}, s383=N1_S0_383)
    S["controls/NCUT.json"] = _mustfail_syn(NCUT_ARGS, [0, 383], {"tail_rule_broken": True})
    S["controls/GRD.json"] = {"inputs": {"m": 2, "eta0": "120"}, "plants": {}, "instrument_files_sha256": dict(ST_SHA), "exceptions": [],
                              "completed": True, "status_ok": False, "status": "REFUSED domain guard", "domain_guard": {"pass": False},
                              "stopped": "REFUSED by domain guard: h/2 = 61/2 >= R = 30"}
    return S, pins


ST_NULL_FRAC = "0.97"     # selftest only: at M_max = 330 the null and the staircase differ by 3.7 percent (sealed value 0.95 at M_MAX)


def _score(S, pins, tmp_t1, drop=(), c_rate="3.0", null_frac=ST_NULL_FRAC):
    tmp = tempfile.mkdtemp(prefix="zt2_selftest_")
    try:
        for rel, d in S.items():
            if rel in drop:
                continue
            p = os.path.join(tmp, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            json.dump(d, open(p, "w"))
        sc = Scorer(tmp, mmax=ST_MMAX, n4_unit="b01:0mod4", sha_files=ST_SHA, c_rate=c_rate, t1_dir=tmp_t1, t1_pins=pins, quiet=True,
                     null_frac=null_frac, offend_units=ST_OFFEND)
        ov, st = sc.run()
        return ov, st, sc.items
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def selftest():
    print("SELFTEST verdict_zero_t2.py sha256 %s" % hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest())
    tmp_t1 = tempfile.mkdtemp(prefix="zt2_selftest_t1_")
    try:
        base, pins = _syn_set(tmp_t1)
        u0 = units_of(ST_MMAX)["b00:odd"]
        pd0 = "units/" + Scorer.pdname(u0)
        env0 = "units/" + Scorer.envname(u0)
        cases = [("clean synthetic set (M_max = %d)" % ST_MMAX, base, (), "3.0", "HOLD", {})]
        s = copy.deepcopy(base)
        del s[pd0]["degrees"]["283"]["L1"]
        cases.append(("PLANT missing key: row m=283 L1 deleted", s, (), "3.0", "FAILED", {"PTS": "FAIL"}))
        s = copy.deepcopy(base)
        s[pd0]["degrees"]["285"]["cval"] = "[0.0400 +/- 1e-40]"
        cases.append(("PLANT wrong value: row m=285 cval does not match the closed form", s, (), "3.0", "FAILED", {"PTS": "FAIL"}))
        s = copy.deepcopy(base)
        s[pd0]["degrees"]["287"]["P"] = "[700.0 +/- 1e-30]"
        cases.append(("PLANT wrong value: row m=287 P differs (cval recomputed from it misses the row cval)", s, (), "3.0", "FAILED", {"PTS": "FAIL"}))
        s = copy.deepcopy(base)
        s[pd0]["exceptions"] = [{"where": "m=289", "tb": "synthetic"}]
        s[pd0]["completed"] = False
        s[pd0]["degrees"]["289"] = {"m": 289, "exception": "synthetic", "status_ok": False}
        cases.append(("PLANT crash: per-degree exception at m=289", s, (), "3.0", "VOID", {"PTS": "VOID"}))
        s = copy.deepcopy(base)
        s[env0]["completed"] = False
        s[env0]["exceptions"] = [{"where": "cell 7", "tb": "synthetic"}]
        cases.append(("PLANT crash: envelope b00:odd exception (its unit's rows are VOID too)", s, (), "3.0", "VOID", {"ENV": "VOID", "PTS": "VOID"}))
        cases.append(("PLANT missing file: PD of b00:odd absent", base, (pd0,), "3.0", "FAILED", {"PTS": "FAIL", "COV": "FAIL"}))
        s = copy.deepcopy(base)
        s[env0]["plants"] = {"dd2": True}
        cases.append(("PLANT plant not empty: envelope b00:odd carries dd2", s, (), "3.0", "FAILED", {"ENV": "FAIL"}))
        s = copy.deepcopy(base)
        s[pd0]["rs_guard"] = {"pass": False}
        cases.append(("PLANT running-sum guard failed in unit b00:odd", s, (), "3.0", "FAILED", {"PTS": "FAIL"}))
        s = copy.deepcopy(base)
        s[pd0]["degrees"]["291"]["P"] = "not a ball"
        cases.append(("PLANT scorer crash: unparsable P string at m=291 (crash = VOID)", s, (), "3.0", "VOID", {"PTS": "VOID", "COV": "VOID"}))
        s = copy.deepcopy(base)
        s["n4/" + Scorer.envname(units_of(ST_MMAX)["b01:0mod4"])]["results"]["S0max"] = "[0.70 +/- 1e-40]"
        cases.append(("PLANT blind instrument: N4 planted S0max = honest value", s, (), "3.0", "FAILED", {"N4": "FAIL"}))
        s = copy.deepcopy(base)
        for c in s["controls/N1.json"]["cells"]:
            if cell_k(c) == 383:
                c["S0"] = "[1.087457446704978383855002591913195952283 +/- 1.40e-40]"
        cases.append(("PLANT wrong value: N1 cell-383 ball differs in the 40th digit", s, (), "3.0", "FAILED", {"N1": "FAIL"}))
        s = copy.deepcopy(base)
        s["controls/NCUT.json"]["results"]["cval"] = "[0.02 +/- 1e-40]"
        cases.append(("PLANT must-fail carries a cval: NCUT", s, (), "3.0", "FAILED", {"NCUT": "FAIL"}))
        s = copy.deepcopy(base)
        s["controls/Z1R.json"]["results"]["e_L"] = "[0.7000000000000000000000000000000000000001 +/- 1e-40]"
        cases.append(("PLANT wrong value: Z1 replay e_L differs from the sealed T1 string", s, (), "3.0", "FAILED", {"Z1R": "FAIL"}))
        s = copy.deepcopy(base)
        s["controls/GRD.json"]["stopped"] = None
        cases.append(("PLANT guard silent: GRD without a refusal", s, (), "3.0", "FAILED", {"GRD": "FAIL"}))
        s = copy.deepcopy(base)
        Pw = arb(s[pd0]["degrees"]["293"]["P"]) + arb("1e-20")
        s[pd0]["degrees"]["293"]["P"] = Pw.str(40, radius=True)
        s[pd0]["degrees"]["293"]["cval"] = pull(Pw, BUD, eta0_of(293))[1].str(40, radius=True)
        cases.append(("PLANT wrong interior P (+1e-20) with a matching cval: only the per-m P recompute sees it", s, (), "3.0", "FAILED", {"PTS": "FAIL"}))
        s = copy.deepcopy(base)
        offn = [k for k in s if k.startswith("controls/OFF_b01_odd")][0]
        s[offn]["cells"][200]["ED"] = "[1.8 +/- 1e-40]"
        cases.append(("PLANT off-end cell 200 ED above the envelope", s, (), "3.0", "FAILED", {"OFFEND": "FAIL"}))
        s = copy.deepcopy(base)
        s[offn]["completed"] = False
        cases.append(("PLANT off-end run crashed: overall VOID (no FAIL), re-run rule applies", s, (), "3.0", "VOID", {"OFFEND": "VOID"}))
        cases.append(("PLANT missing file: off-end b00:odd absent", base, ([k for k in base if k.startswith("controls/OFF_b00_odd")][0],), "3.0",
                      "FAILED", {"OFFEND": "FAIL"}))
        cases.append(("PLANT rate constant too small: C_RATE = 1.0", base, (), "1.0", "FAILED", {"RATE": "FAIL"}))
        s = copy.deepcopy(base)
        s[env0]["results"]["S0max"] = "[0.95 +/- 1e-40]"
        cases.append(("PLANT wrong value: envelope b00:odd S0max outside the K-law band", s, (), "3.0", "FAILED", {"KLAW": "FAIL"}))
        cases.append(("NULL at the sealed fraction 0.95 with M_max = 330: not refuted (the null can fail)", base, (), "3.0", "FAILED",
                      {"NULL": "FAIL"}, NULL_FRAC))
        allok = True
        for case in cases:
            (nm, S, drop, cr, want_ov, want_items) = case[:6]
            nf = case[6] if len(case) > 6 else ST_NULL_FRAC
            try:
                ov, st, items = _score(S, pins, tmp_t1, drop, cr, nf)
            except Exception as ex:          # a crash of the scorer itself is a selftest failure
                print("SELFTEST BAD  %-80s scorer crashed: %r" % (nm, ex))
                allok = False
                continue
            bad = [(k, st.get(k), v) for k, v in want_items.items() if st.get(k) != v]
            others = [k for k, v in st.items() if v != "PASS" and k not in want_items and k not in ("RATE", "NULL", "KLAW", "N4", "COV", "OFFEND")]
            ok = ov == want_ov and not bad and not others
            if want_ov == "HOLD":
                ok = ok and all(v == "PASS" for v in st.values())
            allok &= ok
            print("SELFTEST %-4s %-80s overall=%-6s %s" % ("ok" if ok else "BAD", nm, ov, ", ".join("%s=%s" % (k, st.get(k)) for k in want_items) +
                  ("" if ok else "  bad=%r others=%r" % (bad, others))))
            for k in want_items:
                print("              %s detail: %s" % (k, items.get(k, ("", ""))[1][:200]))
        print("SELFTEST", "PASS" if allok else "FAIL")
        return 0 if allok else 1
    finally:
        shutil.rmtree(tmp_t1, ignore_errors=True)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="BAR-ZERO-T2 verdict")
    ap.add_argument("--rundir", default=os.path.join(HERE, "runs", "t2"))
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    print("verdict_zero_t2: rundir=%s M_MAX=%d Bud=%s C_RATE=%s pins=%r" % (a.rundir, M_MAX, BUD, C_RATE, SHA_FILES))
    sc = Scorer(a.rundir)
    ov, st = sc.run()
    json.dump({"overall": ov, "items": {k: {"status": v[0], "detail": v[1]} for k, v in sc.items.items()}},
              open(os.path.join(a.rundir, "verdict_zero_t2.json"), "w"), indent=1)
    sys.exit(0)
