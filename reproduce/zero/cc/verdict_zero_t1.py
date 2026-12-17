# verdict_zero_t1.py -- BAR-ZERO-T1 scorer (build seat, 2026-12-17).
# Reads ONLY the result JSONs <rundir>/<ITEM>.json written by run_zero_t1.sh. Every comparator is a literal below and is printed
# in full in BAR-ZERO-T1.md (section "Sealed comparators"). No working file, no sealed-run file of symm/ is read.
# Semantics (BAR section "Verdict semantics", referee fix 4):
#   file absent or unreadable, or any required key absent      -> FAIL
#   run crashed (completed is not True, or exceptions != [])   -> VOID for that item (never a pass, never "failed as expected")
#   overall HOLD only if every scored item is PASS; otherwise FAILED (the VOID items are named; the lead may settle VOID).
# Modes:  --rundir DIR          score a run (default: runs/t1 next to this file)
#         --selftest            synthetic planted cases (missing key, wrong S0, plant not empty, crash, missing file); exits 0 iff all scored as expected
#         --posthoc-dev DIR     POST HOC DRY CHECK on the pre-seal DEV twin JSONs (different m, DEV plant): exercises the code paths only
import sys, os, json, copy, shutil, tempfile

from flint import arb, ctx, fmpq

ctx.prec = 256
HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------------------------------------ sealed comparators (copied into the BAR)
SHA_COMBINED = "07720b67f8e2a47a808ec24e5eb46e8f56371c7e3b75c48f5ec297ae30bbd3fd"
SHA_FILES = {
    "symm_engine.py": "bd20672c42199d6b86ad2e5c5b812e938b15b723ff72a33353a837ef2706c737",
    "symm_theta.py": "120c5ea49b1a630e22f5c9d1bb24a5f1aad081f3eabcbff3a8d9ef3e602918b3",
    "symm_controls.py": "3c8f600719a52ed54a9447fa3a575135e7cfcbb5c97af15ae7889148a1bbac73",
    "symm_tables.py": "07cfad14f8be4eabe42c409117d6bc1e468c517818297b82436f6f56647ed4b9",
    "verdict_symm.py": "3e2434578acb549ff9dc160d04ab9786cce71af39657d5e9dc46c485cdfdf6c3",
    "run_symm.sh": "5d88e7c39be3c2ac38bac421e11d3e3bcac12b93079c9925bcdaf8717a2b1d73",
}
XC, N0 = 4, 20000
NCELLS = 384

# HOLD points: (m, eta0, Bud, T)
POINTS = {"Z1": (320, "19", "1", "0.04695"),
          "Z2": (453, "20", "1", "0.03571"),
          "Z3": (320, "35/2", "8", "0.04451"),
          "Z4": (320, "513/20", "1/20", "0.05824")}
# C0: exact regression of the sealed envelope run ENV_m280 (symm/cc/runs/main/ENV_m280.json, sha e7ec9f4a...)
C0 = (280, "17", "20", "0.04984")
C0_EXACT = {
    "e_G": "[0.002731133913270770058669142688286596861595 +/- 1.89e-43]",
    "e_D": "[9.838852984035242223143522217911796966789 +/- 2.10e-40]",
    "S0max": "[0.8940003103676964852477264856412080144587 +/- 2.74e-41]",
    "e_R": "[2.213544204477120422413837375030546921723e-1284 +/- 2.85e-1324]",
    "e_L": "[9.841584117948512993202191360600083563650 +/- 3.86e-40]",
}
C0_P = "[637.6471697216966062391616928165165000620 +/- 2.63e-38]"
# cval of m = 280 at Bud 20 in the sealed table run (symm/cc/runs/main/D_perdegree.json, sha 9a5938ac...): C0's cval ball must intersect it
C0_CVAL_FL = "[0.04983003059556183868381159071698425644745 +/- 2.80e-42]"
# N1: exact regression of sealed B.2 (symm/cc/runs/main/B2_m320.json, sha 7b2365a5...)
N1_ARGS = (320, "17")
N1_S0_383 = "[1.087457446704978383855002591913195952282 +/- 1.40e-40]"
N1_D1_FAIL = list(range(339, 384))
# must-fails
N2_ARGS = (453, "35/2")
N3_ARGS = (453, "17")
# N4: planted error (coefficients d_2 instead of d_321) at the Z1 point
N4_ARGS = (320, "19", "1")
N4_PLANTS = {"dd2": True}
N4_UP = "0.02"
# predictions
S1_BANDS = {"Z1": ("0.40", "0.45"), "Z2": ("0.40", "0.45"), "Z3": ("0.80", "0.88"), "Z4": ("0.030", "0.040")}
S2_BAND = ("0.97", "1.02")
WORST_CELL = 383
# theory-free nulls (height-17 staircase, no theory): quadratic in 1/m through (200, 250, 280); power law through (250, 280)
NULL_Q = {320: "0.04554", 453: "0.03765"}
NULL_PW = {320: "0.04510", 453: "0.03480"}
NULL_BAND = "0.05"
ORDER = ["C0", "N1", "Z1", "Z2", "Z3", "Z4", "N2", "N3", "N4"]


# ------------------------------------------------------------------------------------------------ helpers
def q(s):
    p = [int(x) for x in str(s).split("/")]
    return fmpq(p[0], p[1] if len(p) > 1 else 1)


def A(s):
    """a ball for a literal: decimal strings via arb, rationals 'p/q' exactly."""
    s = str(s)
    return arb(q(s)) if "/" in s else arb(s)


def UPb(x):
    return arb(arb(x).upper())


def LOb(x):
    return arb(arb(x).lower())


def lt(x, y):
    """certain x < y for balls."""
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


def pull(P, Bud, eta0):
    """[LS] section 6 / spec 6.2 closed form, recomputed here independently of the engine's own cval."""
    e = arb(q(eta0))
    G0 = (arb(P) - A(Bud)) / (2 * e) - 2 / (e ** 2 - 1)
    if not (G0.lower() > 0):
        return G0, None
    return G0, (1 + 2 * G0).log() / (4 * G0)


class Missing(Exception):
    pass


def need(d, *path):
    x = d
    for p in path:
        if not isinstance(x, dict) or p not in x or x[p] is None:
            raise Missing("/".join(str(t) for t in path))
        x = x[p]
    return x


class Scorer:
    def __init__(self, rundir, posthoc=False, quiet=False):
        self.rundir = rundir
        self.posthoc = posthoc
        self.quiet = quiet
        self.items = {}
        self.data = {}

    def put(self, item, status, detail):
        self.items[item] = (status, detail)
        if not self.quiet:
            tag = "POST HOC DRY CHECK  " if self.posthoc else ""
            print("%s%-8s %-5s %s" % (tag, item, status, detail), flush=True)

    def load(self, name):
        p = os.path.join(self.rundir, name + ".json")
        if not os.path.exists(p):
            return None, "file absent: %s" % p
        try:
            return json.load(open(p)), None
        except Exception as ex:
            return None, "unreadable JSON: %r" % ex

    # --------------------------------------------------------------- common gates
    def common(self, d, m, eta0, bud, T, plants):
        """returns (status, problems). VOID on crash; FAIL on any missing / wrong key."""
        f = []
        if "completed" not in d or not isinstance(d.get("exceptions"), list):
            return "FAIL", ["missing key completed/exceptions"]
        if d.get("completed") is not True or d.get("exceptions") != []:
            exc = [e.get("where") for e in (d.get("exceptions") or [])]
            return "VOID", ["crash: completed=%r exceptions at %r" % (d.get("completed"), exc)]
        if d.get("instrument_sha256") != SHA_COMBINED:
            f.append("instrument_sha256 %r != sealed" % d.get("instrument_sha256"))
        per = d.get("instrument_files_sha256") or {}
        for k, v in SHA_FILES.items():
            if per.get(k) != v:
                f.append("file sha %s %r" % (k, per.get(k)))
        pl = dict(d.get("plants") or {})
        if self.posthoc:
            pl.pop("DEV", None)
        if pl != plants:
            f.append("plants %r != %r" % (pl, plants))
        inp = d.get("inputs") or {}
        want = {"m": m, "eta0": eta0, "x_c": XC, "N0": N0, "route": "B", "method": "U", "Bud": bud, "T": T, "cell_subset": None,
                "kchecks_only": False}
        bad = {k: inp.get(k, "<absent>") for k in want if inp.get(k, "<absent>") != want[k]}
        if bad:
            if self.posthoc:
                f.append("POST HOC: inputs differ from the sealed point (expected for twins): %r" % bad)
            else:
                f.append("inputs %r != sealed %r" % (bad, {k: want[k] for k in bad}))
        if d.get("stopped"):
            f.append("stopped: %s" % d.get("stopped"))
        K = d.get("K") or {}
        for k in ["K1", "K2", "K3", "K4", "K5", "K6", "K7"]:
            if k not in K:
                f.append("K-check %s absent" % k)
        if K.get("all_pass") is not True:
            f.append("K all_pass %r" % K.get("all_pass"))
        if (d.get("D0") or {}).get("pass") is not True:
            f.append("D0 %r" % (d.get("D0") or {}).get("pass"))
        cells = d.get("cells")
        if not isinstance(cells, list) or [c.get("k") for c in cells] != list(range(NCELLS)):
            f.append("cells != 0..383")
        if not isinstance(d.get("blockS"), dict) or "S0" not in d["blockS"]:
            f.append("block S absent")
        return ("FAIL" if f else "PASS"), f

    def hold_checks(self, d, m, eta0, bud, T):
        f = []
        r = d.get("results") or {}
        if self.posthoc and (d.get("inputs") or {}).get("Bud"):
            bud = d["inputs"]["Bud"]          # POST HOC only: a twin is scored at its own budget
        for k in ["G1_all_cells", "D1_all_cells", "blockS_G1", "blockS_D1", "R0", "L1", "L2", "radius_rule_pass"] + (["L3"] if T else []):
            if r.get(k) is not True:
                f.append("%s=%r" % (k, r.get(k, "<absent>")))
        if r.get("n_cells") != NCELLS:
            f.append("n_cells=%r" % r.get("n_cells"))
        try:
            eL = need(r, "e_L")
            for k in ["e_G", "e_D", "e_R", "e_L", "S0max", "cval"]:
                if not radius_ok(need(r, k)):
                    f.append("radius rule %s" % k)
            if not radius_ok(need(d, "consts", "P")):
                f.append("radius rule P")
            if not (UPb(eL) <= LOb(A(bud))):
                f.append("UP(e_L)=%s > Bud %s" % (UPb(eL).str(8), bud))
            G0, cv = pull(need(d, "consts", "P"), bud, eta0)
            ce = arb(need(r, "cval"))
            if cv is None:
                f.append("recomputed G0 not > 0")
            else:
                if not cv.overlaps(ce):
                    f.append("recomputed cval %s does not meet engine cval %s" % (cv.str(15), ce.str(15)))
                if T and not lt(cv, A(T)) or T and not lt(ce, A(T)):
                    f.append("UP(cval)=%s not < T %s" % (UPb(ce).str(12), T))
        except Missing as ex:
            f.append("missing key %s" % ex)
        return f

    def fchecks(self, d, eta0):
        """F.2, F.4, F.5 of the sealed spec at this height (exact rationals; p1 from the run)."""
        f = []
        e = q(eta0)
        try:
            sig = q(need(d, "consts", "sigma1"))
            h = q(need(d, "consts", "h"))
            p1 = arb(need(d, "consts", "p1"))
        except Missing as ex:
            return ["missing key %s" % ex], None
        if sig != (1 + e) / 2 or h != sig + fmpq(1, 2):
            f.append("sigma1/h inconsistent with eta0")
        f2 = 2 * arb(h) * (1 - UPb(p1) / 4) - 1 / arb(h)
        if not (f2.lower() >= 0):
            f.append("F.2 fails: %s" % f2.str(8))
        if not (e * e >= 5):
            f.append("F.4 fails")
        if not (e >= h):
            f.append("F.5 fails")
        return f, "F.2 margin %s, F.4 eta0^2=%s, F.5 eta0-h=%s" % (f2.str(6), e * e, e - h)

    def s0_cells(self, d):
        return {c["k"]: c.get("S0") for c in d.get("cells", [])}

    # --------------------------------------------------------------- items
    def item_hold(self, name, m, eta0, bud, T, extra=None):
        d, err = self.load(name)
        if d is None:
            self.put(name, "FAIL", err)
            return None
        self.data[name] = d
        st, f = self.common(d, m, eta0, bud, T, {})
        if st == "VOID":
            self.put(name, "VOID", "; ".join(f))
            return d
        f += self.hold_checks(d, m, eta0, bud, T)
        if extra:
            f += extra(d)
        r = d.get("results") or {}
        if f:
            self.put(name, "FAIL", "; ".join(f))
        else:
            self.put(name, "PASS", "m=%d eta0=%s Bud=%s: e_L=%s S0max=%s UP(cval)=%s < %s" % (
                m, eta0, bud, arb(r["e_L"]).str(8), arb(r["S0max"]).str(8), UPb(r["cval"]).str(12), T))
        return d

    def c0_extra(self, d):
        f = []
        r = d.get("results") or {}
        for k, v in C0_EXACT.items():
            if r.get(k) != v:
                f.append("C0 regression %s: %r != sealed %r" % (k, r.get(k), v))
        if (d.get("consts") or {}).get("P") != C0_P:
            f.append("C0 regression P %r" % (d.get("consts") or {}).get("P"))
        if r.get("cval") is not None and not arb(r["cval"]).overlaps(arb(C0_CVAL_FL)):
            f.append("C0 cval does not meet the sealed table value")
        return f

    def item_mustfail(self, name, m, eta0, cells_lo1, exact=None):
        d, err = self.load(name)
        if d is None:
            self.put(name, "FAIL", err)
            return
        self.data[name] = d
        st, f = self.common(d, m, eta0, None, None, {})
        if st == "VOID":
            self.put(name, "VOID", "; ".join(f))
            return
        r = d.get("results") or {}
        if r.get("D1_all_cells") is not False:
            f.append("D1_all_cells=%r (must be False)" % r.get("D1_all_cells", "<absent>"))
        for k in ("e_L", "cval", "L1"):
            if k in r:
                f.append("results carries %s (a must-fail must refuse by omission)" % k)
        S0 = self.s0_cells(d)
        shown = []
        for k in cells_lo1:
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
            f.append("cell 383 S0 %r != sealed B.2 ball %r" % (S0.get(383), N1_S0_383))
        r = d.get("results") or {}
        if r.get("D1_fail_cells") != N1_D1_FAIL:
            f.append("D1_fail_cells differ from sealed B.2 (339..383)")
        if r.get("blockS_D1") is not True:
            f.append("block S D1 %r (sealed B.2: True)" % r.get("blockS_D1"))
        return f

    def item_n4(self):
        name = "N4"
        d, err = self.load(name)
        if d is None:
            self.put(name, "FAIL", err)
            return
        self.data[name] = d
        m, eta0, bud = N4_ARGS
        st, f = self.common(d, m, eta0, bud, None, N4_PLANTS)
        if st == "VOID":
            self.put(name, "VOID", "; ".join(f))
            return
        r = d.get("results") or {}
        s = r.get("S0max")
        if s is None:
            f.append("missing key results/S0max")
        elif not (UPb(s) < LOb(A(N4_UP))):
            f.append("planted run UP(S0max)=%s not < %s: the instrument does not see the coefficient degree" % (UPb(s).str(8), N4_UP))
        z1 = self.data.get("Z1")
        z1s = None if z1 is None else (z1.get("results") or {}).get("S0max")
        if not f and (z1s is None or self.items.get("Z1", ("",))[0] == "VOID"):
            self.put(name, "VOID", "no honest partner: Z1 S0max unavailable, the plant contrast has no content")
            return
        if not f and not (LOb(z1s) >= UPb(A(N4_UP))):
            f.append("honest Z1 LO(S0max)=%s not >= %s: the control could not fail" % (LOb(z1s).str(8), N4_UP))
        self.put(name, "FAIL" if f else "PASS", "; ".join(f) if f else "planted UP(S0max)=%s < %s <= honest Z1 LO(S0max)=%s" % (
            UPb(s).str(6), N4_UP, LOb(z1s).str(6)))

    # --------------------------------------------------------------- predictions on the HOLD runs
    def preds(self):
        z = {k: self.data.get(k) for k in POINTS}
        ok = {k: self.items.get(k, ("FAIL",))[0] == "PASS" for k in POINTS}

        def r(k, key):
            return (z[k].get("results") or {}).get(key) if z[k] else None

        # F-checks
        f, info = [], []
        for k, (m, eta0, bud, T) in POINTS.items():
            if z[k] is None or self.items[k][0] == "VOID":
                f.append("%s unavailable" % k)
                continue
            ff, inf = self.fchecks(z[k], eta0)
            f += ["%s: %s" % (k, x) for x in ff]
            info.append("%s %s" % (k, inf))
        self.put("F", "FAIL" if f else "PASS", "; ".join(f) if f else " | ".join(info))
        # S1 bands
        f, info = [], []
        for k, (lo, hi) in S1_BANDS.items():
            s = r(k, "S0max")
            if s is None:
                f.append("%s S0max absent" % k)
            elif not (LOb(s) >= UPb(A(lo)) and UPb(s) <= LOb(A(hi))):
                f.append("%s S0max %s outside [%s, %s]" % (k, arb(s).str(8), lo, hi))
            else:
                info.append("%s %s in [%s, %s]" % (k, arb(s).str(6), lo, hi))
        self.put("S1", "FAIL" if f else "PASS", "; ".join(f) if f else ", ".join(info))
        # S2 consistency
        a1, a2 = r("Z1", "S0max"), r("Z2", "S0max")
        if a1 is None or a2 is None:
            self.put("S2", "FAIL", "S0max absent (Z1 or Z2)")
        else:
            rat = arb(a2) / arb(a1)
            good = LOb(rat) >= UPb(A(S2_BAND[0])) and UPb(rat) <= LOb(A(S2_BAND[1]))
            self.put("S2", "PASS" if good else "FAIL", "CONSISTENCY (not evidence): S0max(Z2)/S0max(Z1) = %s, band [%s, %s]" % (
                rat.str(8), S2_BAND[0], S2_BAND[1]))
        # H height order at m = 320: X(Z4) < X(Z1) < X(Z3), X in {S0max, e_D}
        f, info = [], []
        for key in ("S0max", "e_D"):
            v4, v1, v3 = r("Z4", key), r("Z1", key), r("Z3", key)
            if None in (v4, v1, v3):
                f.append("%s absent" % key)
                continue
            if not (lt(v4, v1) and lt(v1, v3)):
                f.append("%s order fails: %s, %s, %s" % (key, arb(v4).str(6), arb(v1).str(6), arb(v3).str(6)))
            else:
                info.append("%s: %s < %s < %s" % (key, arb(v4).str(6), arb(v1).str(6), arb(v3).str(6)))
        self.put("H", "FAIL" if f else "PASS", "PREDICTION (height order, m=320, 513/20 < 19 < 35/2): " + ("; ".join(f) if f else "; ".join(info)))
        # S4 worst cell
        f, info = [], []
        for k in POINTS:
            if z[k] is None:
                f.append("%s absent" % k)
                continue
            S0 = self.s0_cells(z[k])
            bs = (z[k].get("blockS") or {}).get("S0")
            w = S0.get(WORST_CELL)
            if w is None or bs is None or any(v is None for v in S0.values()):
                f.append("%s per-cell S0 incomplete" % k)
                continue
            others = [v for kk, v in S0.items() if kk != WORST_CELL] + [bs]
            if not all(lt(v, w) for v in others):
                f.append("%s: cell %d is not the certified maximum" % (k, WORST_CELL))
            elif r(k, "S0max") != w:
                f.append("%s: S0max string differs from cell %d S0" % (k, WORST_CELL))
            else:
                info.append(k)
        self.put("S4", "FAIL" if f else "PASS", "; ".join(f) if f else "worst S0 cell is 383 (certified, vs all cells and block S) in " + ", ".join(info))
        # theory-free null
        refuted = ok["Z2"] and (ok["Z1"] or ok["Z3"] or ok["Z4"])
        lines = []
        for k, (m, eta0, bud, T) in POINTS.items():
            c = r(k, "cval")
            if c is None:
                continue
            ds = []
            for nm, tab in (("quad", NULL_Q), ("pow", NULL_PW)):
                rel = abs(arb(c) - A(tab[m])) / A(tab[m])
                ds.append("%s %s" % (nm, rel.str(3)))
            close = any(abs(arb(c) - A(tab[m])) / A(tab[m]) < A(NULL_BAND) for tab in (NULL_Q, NULL_PW))
            lines.append("%s c=%s vs null (%s): %s" % (k, arb(c).str(6), ", ".join(ds),
                                                      "NOT EVIDENCE (within 5%)" if close else "differs >5% (height effect of the closed form; not a theory test)"))
        self.put("NULL", "PASS" if refuted else "FAIL", "intrinsic-ceiling null (FAIL at every height for m >= 305) %s; c-values: %s" % (
            "REFUTED by certified HOLDs at m=320 and m=453" if refuted else "NOT refuted", " | ".join(lines) if lines else "none"))

    def run(self):
        c0m, c0e, c0b, c0t = C0
        self.item_hold("C0", c0m, c0e, c0b, c0t, extra=self.c0_extra)
        self.item_mustfail("N1", N1_ARGS[0], N1_ARGS[1], [383], exact=self.n1_exact)
        for k, (m, eta0, bud, T) in POINTS.items():
            self.item_hold(k, m, eta0, bud, T)
        self.item_mustfail("N2", N2_ARGS[0], N2_ARGS[1], [0, 383])
        self.item_mustfail("N3", N3_ARGS[0], N3_ARGS[1], [383])
        self.item_n4()
        self.preds()
        return self.overall()

    def overall(self):
        groups = {"CONTROLS (C0, N1-N4, F)": ["C0", "N1", "N2", "N3", "N4", "F"], "POINTS (Z1-Z4)": list(POINTS),
                  "PREDICTIONS (S1, H, S4, NULL)": ["S1", "H", "S4", "NULL"], "CONSISTENCY (S2)": ["S2"]}
        fails = [k for k, v in self.items.items() if v[0] == "FAIL"]
        voids = [k for k, v in self.items.items() if v[0] == "VOID"]
        if not self.quiet:
            for g, ks in groups.items():
                sts = [self.items.get(k, ("MISSING",))[0] for k in ks]
                print("%-32s %s" % (g, "PASS" if all(s == "PASS" for s in sts) else "NOT PASS (" + ", ".join("%s %s" % (k, s) for k, s in zip(ks, sts) if s != "PASS") + ")"))
        if not fails and not voids:
            ov = "HOLD"
        else:
            ov = "FAILED"
        detail = "" if ov == "HOLD" else " (FAIL: %s; VOID: %s%s)" % (", ".join(fails) or "none", ", ".join(voids) or "none",
                                                                   "; no item FAILed, the lead may settle VOID" if not fails else "")
        if not self.quiet:
            print("%sBAR-ZERO-T1 OVERALL: %s%s" % ("POST HOC DRY CHECK (not a verdict)  " if self.posthoc else "", ov, detail), flush=True)
        return ov, {k: v[0] for k, v in self.items.items()}


# ------------------------------------------------------------------------------------------------ selftest (synthetic, planted)
P_SYN = {(320, "19"): "[749.70830219542028701 +/- 8.02e-19]", (453, "20"): "[1137.5606102788417596 +/- 4.62e-18]",
         (320, "35/2"): "[749.33929522268020728 +/- 1.89e-18]", (320, "513/20"): "[751.27171948944142190 +/- 2.54e-18]"}


def _syn_run(m, eta0, bud, T, plants, s0_383, s0_other, holds=True, d1_fail=None, label=None):
    sig = (1 + q(eta0)) / 2
    d = {"label": label, "inputs": {"m": m, "eta0": eta0, "x_c": XC, "N0": N0, "route": "B", "method": "U", "Bud": bud, "T": T,
                                    "cell_subset": None, "kchecks_only": False},
         "plants": dict(plants), "instrument_sha256": SHA_COMBINED, "instrument_files_sha256": dict(SHA_FILES), "exceptions": [],
         "consts": {"P": C0_P if m == 280 else P_SYN.get((m, eta0), "[700.0 +/- 1e-30]"), "p1": "[0.49 +/- 1e-30]",
                    "sigma1": str(sig), "h": str(sig + fmpq(1, 2))},
         "K": {k: {"pass": True} for k in ["K1", "K2", "K3", "K4", "K5", "K6", "K7"]}, "D0": {"pass": True}, "completed": True}
    d["K"]["all_pass"] = True
    d1_fail = d1_fail or []
    cells = []
    for k in range(NCELLS):
        s = s0_383 if k == 383 else s0_other(k)
        cells.append({"k": k, "S0": s, "G1": True, "D1": k not in d1_fail})
    d["cells"] = cells
    d["blockS"] = {"S0": s0_other(0), "G1": True, "D1": True}
    r = {"G1_all_cells": True, "D1_all_cells": not d1_fail, "n_cells": NCELLS, "G1_fail_cells": [], "D1_fail_cells": list(d1_fail),
         "blockS_G1": True, "blockS_D1": True}
    if holds:
        if m == 280:
            r.update(C0_EXACT)
        else:
            r.update(e_G="[0.002 +/- 1e-43]", e_D="[%s +/- 1e-41]" % {"19": "0.72", "20": "0.71", "35/2": "6.06", "513/20": "0.029"}[eta0],
                     S0max=s0_383, e_R="[1e-1800 +/- 1e-1840]")
            r["e_L"] = (arb(r["e_G"]) + arb(r["e_D"]) + arb(r["e_R"])).str(40, radius=True)
        r.update(R0=True, radius_rule_pass=True, radius_rule_violations=[])
        if bud is not None:
            G0, cv = pull(d["consts"]["P"], bud, eta0)
            r.update(L1=True, L2=True, G0=G0.str(40, radius=True), cval=cv.str(40, radius=True))
            if T is not None:
                r["L3"] = True
    d["results"] = r
    return d


def _syn_set():
    S = {}
    lin = lambda top: (lambda k: "[%.12f +/- 1e-41]" % (float(top) * (1 - (383 - k) / 1000.0)))
    S["C0"] = _syn_run(280, "17", "20", "0.04984", {}, C0_EXACT["S0max"], lin("0.894"))
    S["N1"] = _syn_run(320, "17", None, None, {}, N1_S0_383, lambda k: "[1.05 +/- 1e-40]" if k >= 339 else "[0.95 +/- 1e-40]",
                       holds=False, d1_fail=N1_D1_FAIL)
    for k, (m, eta0, bud, T) in POINTS.items():
        top = {"Z1": "0.4228", "Z2": "0.4206", "Z3": "0.8408", "Z4": "0.0344"}[k]
        S[k] = _syn_run(m, eta0, bud, T, {}, "[%s +/- 1e-41]" % top, lin(top))
    S["N2"] = _syn_run(453, "35/2", None, None, {}, "[1.66 +/- 1e-40]", lambda k: "[1.16 +/- 1e-40]", holds=False, d1_fail=list(range(384)))
    S["N2"]["results"]["blockS_D1"] = False
    S["N3"] = _syn_run(453, "17", None, None, {}, "[4.6 +/- 1e-40]", lambda k: "[1.5 +/- 1e-40]", holds=False, d1_fail=list(range(384)))
    S["N4"] = _syn_run(320, "19", "1", None, {"dd2": True}, "[0.003 +/- 1e-43]", lin("0.003"))
    return S


def _score_set(S, drop=()):
    tmp = tempfile.mkdtemp(prefix="zt1_selftest_")
    try:
        for k, d in S.items():
            if k in drop:
                continue
            json.dump(d, open(os.path.join(tmp, k + ".json"), "w"))
        sc = Scorer(tmp, quiet=True)
        ov, st = sc.run()
        return ov, st, sc.items
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def selftest():
    cases = []
    base = _syn_set()
    cases.append(("clean synthetic set", base, (), "HOLD", {}))
    s = copy.deepcopy(base)
    del s["Z1"]["results"]["L1"]
    cases.append(("PLANT missing key: Z1 results/L1 deleted", s, (), "FAILED", {"Z1": "FAIL"}))
    s = copy.deepcopy(base)
    for c in s["N1"]["cells"]:
        if c["k"] == 383:
            c["S0"] = "[1.087457446704978383855002591913195952283 +/- 1.40e-40]"   # last digit changed: still > 1, but not the sealed ball
    cases.append(("PLANT wrong S0: N1 cell 383 ball differs from sealed B.2 in the 40th digit", s, (), "FAILED", {"N1": "FAIL"}))
    s = copy.deepcopy(base)
    s["Z1"]["results"]["S0max"] = "[0.47 +/- 1e-41]"
    s["Z1"]["cells"][383]["S0"] = "[0.47 +/- 1e-41]"
    cases.append(("PLANT wrong S0: Z1 S0max = 0.47, outside the S1 band [0.40, 0.45]", s, (), "FAILED", {"S1": "FAIL"}))
    s = copy.deepcopy(base)
    s["Z2"]["plants"] = {"dd2": True}
    cases.append(("PLANT plant-not-empty: Z2 carries plants {dd2: True}", s, (), "FAILED", {"Z2": "FAIL"}))
    s = copy.deepcopy(base)
    s["Z3"]["exceptions"] = [{"where": "cell 200", "tb": "synthetic"}]
    s["Z3"]["completed"] = False
    cases.append(("PLANT crash: Z3 exception in cell 200", s, (), "FAILED", {"Z3": "VOID"}))
    cases.append(("PLANT missing file: N3.json absent", base, ("N3",), "FAILED", {"N3": "FAIL"}))
    s = copy.deepcopy(base)
    s["N4"]["results"]["S0max"] = "[0.42 +/- 1e-41]"
    cases.append(("PLANT blind instrument: N4 planted S0max = honest value", s, (), "FAILED", {"N4": "FAIL"}))
    s = copy.deepcopy(base)
    s["N2"]["results"]["cval"] = "[0.03 +/- 1e-40]"
    cases.append(("PLANT must-fail carries a cval: N2", s, (), "FAILED", {"N2": "FAIL"}))
    s = copy.deepcopy(base)
    s["Z1"]["inputs"]["x_c"] = 5
    cases.append(("PLANT forbidden --xc: Z1 x_c = 5", s, (), "FAILED", {"Z1": "FAIL"}))
    allok = True
    for (nm, S, drop, want_ov, want_items) in cases:
        ov, st, items = _score_set(S, drop)
        bad = [(k, st.get(k), v) for k, v in want_items.items() if st.get(k) != v]
        others = [k for k, v in st.items() if v != "PASS" and k not in want_items and k not in ("N4",) + tuple(
            ["S1", "S2", "H", "S4", "NULL", "F"])]
        ok = ov == want_ov and not bad and not others
        if want_ov == "HOLD":
            ok = ok and all(v == "PASS" for v in st.values())
        allok &= ok
        print("SELFTEST %-4s %-78s overall=%-6s %s" % ("ok" if ok else "BAD", nm, ov,
              ", ".join("%s=%s" % (k, st.get(k)) for k in want_items) + ("" if ok else "  bad=%r others=%r" % (bad, others))))
        for k in want_items:
            print("              %s detail: %s" % (k, items.get(k, ("", ""))[1][:220]))
    print("SELFTEST", "PASS" if allok else "FAIL")
    return 0 if allok else 1


# ------------------------------------------------------------------------------------------------ POST HOC dry check on the DEV twins
DEV_MAP = {"Z1": "dev_m324_eta19.json", "Z2": "dev_m457_eta20.json", "Z3": "dev_m324_eta35_2.json", "Z4": "dev_m324_eta513_20.json",
           "N2": "dev_m457_eta35_2.json", "N3": "dev_m457_eta17.json", "N1": "dev_m324_eta17.json"}


def posthoc(devdir):
    print("=" * 110)
    print("POST HOC DRY CHECK -- NOT A VERDICT. Inputs are the pre-seal DEV twin JSONs (m = 324 / 457, plant DEV, Bud of the twin),")
    print("mapped onto item names to exercise the scorer's code paths. Thresholds T and the exact regressions are for the sealed")
    print("points, so twin mismatches are expected. C0 and N4 have no twin (absent -> FAIL by the missing-file rule).")
    print("=" * 110)
    tmp = tempfile.mkdtemp(prefix="zt1_posthoc_")
    try:
        for k, f in DEV_MAP.items():
            shutil.copy(os.path.join(devdir, f), os.path.join(tmp, k + ".json"))
        sc = Scorer(tmp, posthoc=True)
        sc.run()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="BAR-ZERO-T1 verdict")
    ap.add_argument("--rundir", default=os.path.join(HERE, "runs", "t1"))
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--posthoc-dev", default=None)
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    if a.posthoc_dev:
        sys.exit(posthoc(a.posthoc_dev))
    print("verdict_zero_t1: rundir=%s sealed instrument_sha256=%s" % (a.rundir, SHA_COMBINED))
    sc = Scorer(a.rundir)
    ov, st = sc.run()
    json.dump({"overall": ov, "items": {k: {"status": v[0], "detail": v[1]} for k, v in sc.items.items()}},
              open(os.path.join(a.rundir, "verdict_zero_t1.json"), "w"), indent=1)
    sys.exit(0)
