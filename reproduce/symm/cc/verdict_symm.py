# verdict_symm.py -- SYMM build seat. Scores every item of CC-SPEC-SYMM-v3.md section K from the run JSONs in --outdir.
# Every threshold of section K is a literal in this file; no threshold is read from any working file (L.7). The radius rule of
# section 0 is applied here to every scored ball (L.6). A table row is never scored from a JSON that carries a plant flag (L.3).
# A must-fail item counts only if its run completed without exception and the stated certified inequality holds; otherwise VOID (L.4).
# Output: one line per item (PASS / FAIL / VOID / MISSING with the numbers compared), then the verdict lines; verdict_symm.json in --outdir.
import sys, os, json, hashlib

from flint import arb, ctx, fmpq

ctx.prec = 256
HERE = os.path.dirname(os.path.abspath(__file__))
INSTRUMENT_FILES = ["symm_engine.py", "symm_theta.py", "symm_controls.py", "symm_tables.py", "verdict_symm.py", "run_symm.sh"]

# ------------------------------------------------------------------------------------------------ literals (section K)
A0_TOL = "5e-3"
A0_NULL = "0.05"
A0_EPS = {1: 1, 2: 1, 3: -1, 4: 1, 5: -1, 6: 1, 7: 1, 8: 1}
A0_NT = 1600
CBAND = ("0.49200766", "0.49200767")
A2_P = ("0.80139265", "0.80139266")
A2_BUD = "0.01"
A2B = {"e_G": "0.0034368", "e_D": "0.0032346", "e_R": "1e-20"}
A4_TOL = "1e-16"
PREF = ["0.80139265893964063866", "1.3133408171240037166", "2.1824580654142149216", "2.8346118456973806573", "3.9281320833272352474",
        "4.7810757682614531097", "5.9404214793642832502", "6.8454036166118881702", "8.1629998089054735714", "9.2172001600429146376",
        "10.55923799843455429", "11.631506354915614521", "13.103394076937752542", "14.300774735108152862", "15.776381548537370732",
        "16.973821780316580367"]
A5_EG = "1.10"
A5_ED = "1.02"
A5_NEAR = "1.10"
A5_FAR = "250"
A5_ROWS = 288
A5_FAR_MIN = 8   # PROPOSED amendment (build seat, scribe item 1): per run, at least 8 far rows must have LO(Q) > 0 (all 8 of cell 383)
A6_CELLS = 3840
B1_BUD7 = "0.75"
B3_G0 = ("-0.0592", "-0.0590")
B4_P = ("1.31334081", "1.31334082")
B5_ED = "0.0175"
B6_THETA = ("10.21017612", "10.21017613")
B6_TH = "10.21"
B7_LO = "0.5"
B7_UP = "0.2"
R0_MAX = "1e-9"
ENV_EPS = "1e-30"
C_ROWS = {1: ("0.80139266", "0.01", "0.49201"), 2: ("1.31334082", "0.01", "0.48494"), 3: ("2.18245807", "0.01", "0.47352"),
          4: ("2.83461185", "0.02", "0.46553"), 5: ("3.92813208", "0.02", "0.45271"), 6: ("4.78107577", "0.02", "0.44332"),
          7: ("5.94042148", "0.02", "0.43135"), 8: ("6.84540362", "0.03", "0.42267"), 9: ("8.16299981", "0.03", "0.41067"),
          10: ("9.21720016", "0.03", "0.40169"), 11: ("10.55923800", "0.03", "0.39095"), 12: ("11.63150635", "0.04", "0.38296"),
          13: ("13.10339408", "0.04", "0.37255"), 14: ("14.30077474", "0.04", "0.36460"), 15: ("15.77638155", "0.04", "0.35537"),
          16: ("16.97382178", "0.04", "0.34831")}
C_PWIN = "1e-8"
C_MAX = "0.49201"
E_ROWS = {3: ("1.8805051", "0.06", "0.47141"), 4: ("2.4259915", "0.08", "0.46228"), 5: ("3.5542106", "0.10", "0.44447"),
          6: ("4.3344767", "0.12", "0.43325"), 7: ("5.5118438", "0.14", "0.41750"), 8: ("6.3258660", "0.17", "0.40765"),
          9: ("7.6903633", "0.18", "0.39195"), 10: ("8.6816473", "0.21", "0.38172"), 11: ("10.0496976", "0.23", "0.36846"),
          12: ("11.0376711", "0.27", "0.35981"), 13: ("12.5621054", "0.29", "0.34709"), 14: ("13.7014139", "0.33", "0.33849"),
          15: ("15.2072362", "0.36", "0.32775"), 16: ("16.3240631", "0.41", "0.32050")}
E_PWIN = "1e-7"
D_BLOCKS = [(17, 32, "0.10", {"odd": 31, "0mod4": 32, "2mod4": 30}), (33, 64, "0.20", {"odd": 63, "0mod4": 64, "2mod4": 62}),
            (65, 100, "0.40", {"odd": 99, "0mod4": 100, "2mod4": 98}), (101, 160, "1.0", {"odd": 159, "0mod4": 160, "2mod4": 158}),
            (161, 200, "1.8", {"odd": 199, "0mod4": 200, "2mod4": 198}), (201, 250, "6.0", {"odd": 249, "0mod4": 248, "2mod4": 250}),
            (251, 280, "20", {"odd": 279, "0mod4": 280, "2mod4": 278})]
D_NAMED = {17: "0.33978", 32: "0.25265", 33: "0.24812", 64: "0.16222", 65: "0.16044", 100: "0.11607", 101: "0.11533", 160: "0.07920",
           161: "0.07889", 200: "0.06555", 201: "0.06571", 250: "0.05423", 251: "0.05504", 280: "0.04984"}
D_STAIR = [(17, "0.33978"), (32, "0.25265"), (64, "0.16222"), (100, "0.11607"), (160, "0.07920"), (201, "0.06571")]
D2_DEG = [17, 33, 65, 101, 161, 201, 251]
D1_CHAINS = [[4, 8, 12, 16], [2, 6, 10, 14], [1, 3, 5, 7, 9, 11, 13, 15]]


def a(s):
    return arb(s)


def UPv(s):
    return arb(arb(s).upper())


def LOv(s):
    return arb(arb(s).lower())


def le_lit(x, lit):
    """certain x <= lit: UP(x) <= LO(lit)."""
    return bool(arb(x).upper() <= a(lit).lower())


def in_band_up(x, lo, hi):
    """UP(x) in [lo, hi], certain."""
    u = arb(arb(x).upper())
    return bool(u >= a(lo).upper() and u <= a(hi).lower())


def in_window(x, lo, hi):
    """the whole ball x inside [lo, hi]."""
    return bool(arb(x).lower() >= a(lo).upper() and arb(x).upper() <= a(hi).lower())


def radius_ok(s):
    if s is None:
        return False
    x = arb(s)
    if not x.is_finite():
        return False
    if x.upper() < a("1e-300"):
        return True
    am = abs(x.mid())
    if am >= a("1e-20"):
        return bool(x.rad() <= a("1e-20") * (am if am > 1 else arb(1)))
    return bool(x.rad() <= a("1e-3") * am)


def current_sha():
    per = {}
    for f in INSTRUMENT_FILES:
        p = os.path.join(HERE, f)
        if os.path.exists(p):
            per[f] = hashlib.sha256(open(p, "rb").read()).hexdigest()
    return hashlib.sha256("\n".join("%s:%s" % (k, per[k]) for k in sorted(per)).encode()).hexdigest()


class V:
    def __init__(self, outdir, allow_dev):
        self.outdir = outdir
        self.allow_dev = allow_dev
        self.sha = current_sha()
        self.items = {}
        self.sha_bad = []

    def load(self, name):
        p = os.path.join(self.outdir, name + ".json")
        if not os.path.exists(p):
            return None
        d = json.load(open(p))
        if d.get("instrument_sha256") != self.sha:
            self.sha_bad.append(name)
        return d

    def plants(self, d):
        pl = dict(d.get("plants") or {})
        if self.allow_dev:
            pl.pop("DEV", None)
        return pl

    def put(self, item, status, detail):
        self.items[item] = (status, detail)
        print("%-10s %-7s %s" % (item, status, detail), flush=True)


def run_ok(d):
    return d is not None and d.get("completed") is True and not d.get("exceptions")


def cell(d, k):
    for c in d.get("cells", []):
        if c.get("k") == k:
            return c
    return None


class _Upstream(Exception):
    pass


def upstream(v, items, only_absent=False):
    """status inherited from upstream rows: MISSING if any is MISSING, else REFUSED if any is REFUSED (never FAIL); None if all usable."""
    sts = [v.items.get(i, ("MISSING", ""))[0] for i in items]
    if "MISSING" in sts:
        return "MISSING"
    if not only_absent and "REFUSED" in sts:
        return "REFUSED"
    return None


def upstream_detail(v, items):
    return ", ".join("%s %s" % (i, v.items.get(i, ("MISSING", ""))[0]) for i in items if v.items.get(i, ("MISSING", ""))[0] != "PASS")


def score_A5b_runs(runs, keys, v):
    """A.5(b) rows. Near rows: LO(Q) <= UP(U) <= 1.10 UP(Q). Far rows: LO(Q) <= UP(U) <= 250 UP(Q), counted ONLY where LO(Q) > 0;
    a far row whose Q ball contains 0 is VACUOUS (recorded, never a pass); each run needs >= A5_FAR_MIN counted far rows.
    Returns (nrows, worst ratios, vacuous list, failures)."""
    f, vacuous, nrows = [], [], 0
    rworst = {"near": arb(0), "far": arb(0)}
    for m in keys:
        run = runs.get(m, {})
        if v.plants(run):
            f.append("run %s carries plants %r" % (m, v.plants(run)))
        n_far_counted = 0
        for row in run.get("rows", []):
            nrows += 1
            if row.get("exception"):
                f.append("row exception %s %s" % (m, row.get("row")))
                continue
            q, u = arb(row["Q"]), arb(row["U"])
            if row["kind"] == "far" and not bool(q.lower() > 0):
                vacuous.append("%s/%s/%s" % (m, row["cell"], row["row"]))
                continue
            if row["kind"] == "far":
                n_far_counted += 1
            band = A5_NEAR if row["kind"] == "near" else A5_FAR
            if not (q.lower() <= u.upper() and u.upper() <= (a(band) * arb(q.upper())).lower()):
                f.append("row %s cell %s %s ratio %s" % (m, row["cell"], row["row"], (arb(u.upper()) / arb(q.upper())).str(6)))
            rworst[row["kind"]] = rworst[row["kind"]].max(arb(u.upper()) / arb(q.upper()))
        if n_far_counted < A5_FAR_MIN:
            f.append("run %s: only %d far rows with LO(Q) > 0 (need %d)" % (m, n_far_counted, A5_FAR_MIN))
    return nrows, rworst, vacuous, f


def row_checks(d, m, eta0, P_m, Bud, T, pwin, v):
    """C / E row: K1-K7, G1, D0, D1, R0, L1, L2, L3, P window, radius rule, inputs, no plants."""
    if d is None:
        return "MISSING", "no JSON"
    pl = v.plants(d)
    if pl:
        # L.3: a table row carrying a plant flag is REFUSED (not scored); REFUSED is its own status, never counted as FAIL
        return "REFUSED", "plant flags %r: table rows with plants are not scored (L.3)" % pl
    if not run_ok(d):
        return "FAIL", "run not completed or exception"
    inp = d["inputs"]
    xc, N0 = (2, 200) if m <= 32 else (4, 20000)
    if not (inp["m"] == m and fmpq(*[int(x) for x in inp["eta0"].split("/")]) == fmpq(eta0) and inp["x_c"] == xc and inp["N0"] == N0
            and inp["route"] == "B" and inp["method"] == "U" and inp.get("cell_subset") is None):
        return "FAIL", "inputs %r" % inp
    r = d.get("results", {})
    f = []
    if not d.get("K", {}).get("all_pass"):
        f.append("K")
    if not d.get("D0", {}).get("pass"):
        f.append("D0")
    if not r.get("G1_all_cells"):
        f.append("G1")
    if not r.get("D1_all_cells"):
        f.append("D1")
    if not r.get("rem0") or not le_lit(r["rem0"], R0_MAX):
        f.append("R0")
    if not r.get("e_L") or not le_lit(r["e_L"], Bud):
        f.append("L1")
    if not r.get("G0") or not bool(arb(r["G0"]).lower() > 0):
        f.append("L2")
    if not r.get("cval") or not bool(arb(r["cval"]).upper() < a(T).lower()):
        f.append("L3")
    P = d["consts"]["P"]
    if not (bool(arb(P).lower() >= (a(P_m) - a(pwin)).upper()) and bool(arb(P).upper() <= (a(P_m) + a(pwin)).lower())):
        f.append("Pwin")
    if not r.get("radius_rule_pass"):
        f.append("radius(engine) at %r" % (r.get("radius_rule_violations"),))
    for key in ("e_G", "e_D", "e_R", "e_L", "cval", "G0"):
        if r.get(key) is not None and not radius_ok(r[key]):
            f.append("radius:" + key)
    if not radius_ok(P):
        f.append("radius:P")
    det = "P=%s e_L=%s (Bud %s) cval=%s (T %s)" % (arb(P).str(10), arb(r["e_L"]).str(6) if r.get("e_L") else None, Bud,
                                                   arb(r["cval"]).str(10) if r.get("cval") else None, T)
    return ("PASS" if not f else "FAIL"), (det + ("" if not f else " FAILED: " + ",".join(f)))


def score_B2(d, m_expected):
    """B.2 must-fail: run completed without exception (else VOID, L.4), K-checks pass, LO(S0) > 1 in cell 383."""
    if d is None:
        return "MISSING", ""
    if not run_ok(d):
        return "VOID", "must-fail run did not complete without exception (L.4): %s" % (
            (d.get("exceptions") or [{}])[0].get("tb", "").strip().splitlines()[-1:] if d.get("exceptions") else "incomplete")
    if d["inputs"]["m"] != m_expected or d["inputs"]["route"] != "B" or d["inputs"]["method"] != "U":
        return "FAIL", "inputs %r" % d["inputs"]
    c = cell(d, 383)
    ok = d["K"]["all_pass"] and c is not None and c.get("S0") is not None and bool(arb(c["S0"]).lower() > 1)
    return ("PASS" if ok else "FAIL"), "m=%d K=%s cell 383 S0=%s" % (m_expected, d["K"]["all_pass"],
                                                                     arb(c["S0"]).str(6) if c and c.get("S0") else None)


def main(outdir, allow_dev):
    v = V(outdir, allow_dev)
    print("verdict_symm: outdir=%s instrument_sha256=%s%s" % (outdir, v.sha, " (allow-dev: DEV flag ignored)" if allow_dev else ""))
    # ---------------------------------------------------------------- A.0
    d = v.load("A0")
    if d is None:
        v.put("A.0", "MISSING", "")
    elif d.get("exceptions") or any(c.get("exception") for c in d.get("cases", {}).values()):
        v.put("A.0", "VOID", "exception in a case (INSTRUMENT FAIL)")
    else:
        f = []
        cs = d.get("cases", {})
        if d.get("NT") != A0_NT:
            f.append("NT")
        for m in range(1, 9):
            c = cs.get(str(m))
            if c is None:
                f.append("m=%d missing" % m)
                continue
            for y in ("1.1", "1.3", "1.7"):
                R = a(c["per_y"][y]["R1600"])
                if not bool(abs(R - A0_EPS[m]).upper() <= a(A0_TOL).lower()):
                    f.append("m=%d y=%s R=%s" % (m, y, c["per_y"][y]["R1600"]))
        for n in ("N1", "N2", "N3", "N4"):
            c = cs.get(n)
            if c is None:
                f.append(n + " missing")
                continue
            Rs = [a(c["per_y"][y]["R1600"]) for y in ("1.1", "1.3", "1.7")]
            d1 = max([abs(R - 1).lower() for R in Rs])
            d2 = max([abs(R + 1).lower() for R in Rs])
            if not (d1 > a(A0_NULL).upper() and d2 > a(A0_NULL).upper()):
                f.append("%s does not fail the symmetry" % n)
        if cs.get("N4") and cs["N4"].get("M") is not None:
            if [float(x) for x in cs["N4"]["M"]] != [16.5, 17.5, 6.0, 7.0]:
                f.append("N4 shifts %r" % cs["N4"]["M"])
        v.put("A.0", "PASS" if not f else "FAIL", "; ".join(f) if f else "m=1..8 within 5e-3 of eps_m at NT=1600; N1-N4 fail the symmetry")
    # ---------------------------------------------------------------- A.1
    d = v.load("A1")
    if d is None:
        v.put("A.1", "MISSING", "")
    elif not run_ok(d):
        v.put("A.1", "FAIL", "sealed instrument run did not complete")
    else:
        fl = d.get("sealed_flags", {})
        ok = all(fl.get(k) is True for k in ("A_pass", "B_pass", "C_pass", "C_all_pass", "D_pass", "instrument_ok", "cc_run_sha_matches_pin"))
        ok = ok and fl.get("plant") is None and d.get("verdict_overall_holds") is True and all(d.get("pins_ok", {}).values())
        band = in_band_up(d["c_12_1"], *CBAND)
        v.put("A.1", "PASS" if ok and band else "FAIL", "UP(c(12,1))=%s band=%s sealed checks=%s" % (arb(arb(d["c_12_1"]).upper()).str(12), band, ok))
    # ---------------------------------------------------------------- A.2a, A.2b
    d = v.load("A2")
    if d is None:
        v.put("A.2a", "MISSING", "")
        v.put("A.2b", "MISSING", "")
    elif not run_ok(d) or v.plants(d):
        v.put("A.2a", "FAIL", "run incomplete or plant flags %r" % v.plants(d))
        v.put("A.2b", "FAIL", "run incomplete")
    else:
        r = d["results"]
        f = []
        if not (d["K"]["all_pass"] and d["D0"]["pass"] and r.get("G1_all_cells") and r.get("D1_all_cells") and r.get("R0")):
            f.append("K/G1/D0/D1/R0")
        if not in_window(d["consts"]["P"], *A2_P):
            f.append("P")
        if not (r.get("e_L") and le_lit(r["e_L"], A2_BUD)):
            f.append("e_L")
        if not (r.get("cval") and in_band_up(r["cval"], *CBAND)):
            f.append("cval")
        if not r.get("radius_rule_pass"):
            f.append("radius rule violated at %r" % (r.get("radius_rule_violations"),))
        v.put("A.2a", "PASS" if not f else "FAIL", "P=%s e_L=%s UP(cval)=%s %s" % (arb(d["consts"]["P"]).str(12), arb(r["e_L"]).str(6) if r.get("e_L") else None,
              arb(arb(r["cval"]).upper()).str(12) if r.get("cval") else None, ",".join(f)))
        f2 = [k for k, lit in A2B.items() if not (r.get(k) and le_lit(r[k], lit))]
        v.put("A.2b", "PASS" if not f2 else "FAIL", "e_G=%s e_D=%s e_R=%s (<= 0.0034368, 0.0032346, 1e-20) %s" % (
            arb(r["e_G"]).str(8) if r.get("e_G") else None, arb(r["e_D"]).str(8) if r.get("e_D") else None,
            arb(r["e_R"]).str(4) if r.get("e_R") else None, ",".join(f2)))
    # ---------------------------------------------------------------- A.3
    d = v.load("A3")
    if d is None:
        v.put("A.3", "MISSING", "")
    elif not run_ok(d) or v.plants(d) or d["inputs"]["route"] != "A":
        v.put("A.3", "FAIL", "run incomplete / plants / route")
    else:
        r = d["results"]
        ok = (d["D0"]["pass"] and r.get("G1_all_cells") and r.get("D1_all_cells") and r.get("e_L") and le_lit(r["e_L"], A2_BUD)
              and r.get("G0") and bool(arb(r["G0"]).lower() > 0) and r.get("cval") and in_band_up(r["cval"], *CBAND))
        v.put("A.3", "PASS" if ok else "FAIL", "route A m=1: e_G=%s e_D=%s UP(cval)=%s" % (r.get("e_G"), r.get("e_D"),
              arb(arb(r["cval"]).upper()).str(12) if r.get("cval") else None))
    # ---------------------------------------------------------------- A.4
    d = v.load("A4")
    if d is None:
        v.put("A.4", "MISSING", "")
    elif not run_ok(d):
        v.put("A.4", "VOID", "exception")
    else:
        f = []
        for m in range(1, 17):
            P = d["rows"][str(m)]["P"]
            if not (abs(arb(P) - a(PREF[m - 1])).upper() <= a(A4_TOL).lower() and radius_ok(P)):
                f.append(m)
        v.put("A.4", "PASS" if not f else "FAIL", "m=1..16 |P-Pref|<=1e-16" + ("" if not f else " FAILED m=%r" % f))
    # ---------------------------------------------------------------- A.5
    dq, du, db = v.load("A5a_Q"), v.load("A5a_U"), v.load("A5b")
    f = []
    if dq is None or du is None or db is None:
        v.put("A.5", "MISSING", "")
    elif not (run_ok(dq) and run_ok(du) and run_ok(db)) or v.plants(dq) or v.plants(du):
        v.put("A.5", "VOID", "a run did not complete")
    else:
        worst = {"EG": arb(0), "ED": arb(0)}
        for k in range(384):
            cq, cu = cell(dq, k), cell(du, k)
            if cq is None or cu is None or cq.get("EG") is None or cu.get("EG") is None or cq.get("ED") is None or cu.get("ED") is None:
                f.append("cell %d missing" % k)
                continue
            for key, band in (("EG", A5_EG), ("ED", A5_ED)):
                q, u = arb(cq[key]), arb(cu[key])
                if not (q.lower() <= u.upper() and u.upper() <= (a(band) * arb(q.upper())).lower()):
                    f.append("%s cell %d" % (key, k))
                worst[key] = worst[key].max(arb(u.upper()) / arb(q.upper()))
        nrows, rworst, vacuous, fb = score_A5b_runs(db["runs"], ("14", "15", "16", "33"), v)
        f += fb
        if nrows != A5_ROWS:
            f.append("rows=%d" % nrows)
        v.put("A.5", "PASS" if not f else "FAIL", "(a) max EG^U/EG^Q=%s ED=%s (b) %d rows, max near=%s far(counted)=%s; %d far rows VACUOUS (LO(Q)<=0): %s %s" % (
            worst["EG"].str(6), worst["ED"].str(6), nrows, rworst["near"].str(6), rworst["far"].str(6), len(vacuous), ", ".join(vacuous),
            "; ".join(f)))
    # ---------------------------------------------------------------- A.6
    d = v.load("A6")
    if d is None:
        v.put("A.6", "MISSING", "")
    elif not run_ok(d):
        v.put("A.6", "VOID", "exception")
    else:
        h, n = d["honest_3_4"], d["null_1_4"]
        ok = (h["ncells"] == A6_CELLS and h["n_cells_LO_not_positive"] == 0 and d["exact_1_36"]["positive"] and d["exact_1_36"]["equals_1_36"]
              and n["ncells"] == A6_CELLS and n["n_cells_UP_negative"] >= 1)
        v.put("A.6", "PASS" if ok else "FAIL", "min LO Re psi'(3/4+it)=%s; null at 1/4: %d cells UP<0" % (h["min_LO"], n["n_cells_UP_negative"]))
    # ---------------------------------------------------------------- B.1
    d10, d9, d7 = v.load("B1_m10"), v.load("B1_m9"), v.load("B1_m7")
    if None in (d10, d9, d7):
        v.put("B.1", "MISSING", "")
    elif not (run_ok(d10) and run_ok(d9) and run_ok(d7)):
        v.put("B.1", "VOID", "a must-fail run did not complete without exception (L.4)")
    else:
        c10, c9 = cell(d10, 383), cell(d9, 383)
        ok10 = c10 is not None and bool(arb(c10["Glow_minus_e0"]).upper() < 0)
        ok9 = c9 is not None and (bool(arb(c9["Glow_minus_e0"]).upper() < 0) or
                                  (bool(arb(c9["Glow_minus_e0"]).lower() > 0) and c9.get("S0") is not None and bool(arb(c9["S0"]).lower() > 1)))
        r7 = d7["results"]
        ok7 = (r7.get("G1_all_cells") and r7.get("D1_all_cells") and r7.get("e_L") is not None and le_lit(r7["e_L"], B1_BUD7)
               and r7.get("G0") is not None and bool(arb(r7["G0"]).lower() > 0))
        routes = all(x["inputs"]["route"] == "A" and x["inputs"]["method"] == "Q" for x in (d10, d9, d7)) and [x["inputs"]["m"] for x in (d10, d9, d7)] == [10, 9, 7]
        v.put("B.1", "PASS" if (ok10 and ok9 and ok7 and routes) else "FAIL",
              "m=10 cell 383 Glow-e0=%s; m=9 cell 383 Glow-e0=%s S0=%s; m=7 e_L=%s" % (
                  arb(c10["Glow_minus_e0"]).str(5) if c10 else None, arb(c9["Glow_minus_e0"]).str(5) if c9 else None,
                  arb(c9["S0"]).str(5) if c9 and c9.get("S0") else None, arb(r7["e_L"]).str(5) if r7.get("e_L") else None))
    # ---------------------------------------------------------------- B.2
    v.put("B.2", *score_B2(v.load("B2_m320"), 320))
    # ---------------------------------------------------------------- B.3
    d = v.load("B3")
    if d is None:
        v.put("B.3", "MISSING", "")
    elif not run_ok(d):
        v.put("B.3", "VOID", "exception (L.4)")
    else:
        oka = d["a"]["K1"] is not None and d["a"]["K1"]["pass"] is False
        G0 = d["b"]["G0"]
        okb = in_window(G0, *B3_G0) and bool(arb(G0).upper() < 0)
        v.put("B.3", "PASS" if oka and okb else "FAIL", "(a) K1 pass=%s (b) G0=%s" % (d["a"]["K1"]["pass"] if d["a"]["K1"] else None, arb(G0).str(8)))
    # ---------------------------------------------------------------- B.4
    d = v.load("B4")
    if d is None:
        v.put("B.4", "MISSING", "")
    elif not run_ok(d):
        v.put("B.4", "VOID", "exception (L.4)")
    else:
        P = arb(d["P_planted"])
        ok = bool(P.upper() < a(B4_P[0]).lower() or P.lower() > a(B4_P[1]).upper())
        v.put("B.4", "PASS" if ok and d["plants"].get("nu_force") == 0 else "FAIL", "planted P=%s outside [%s, %s]" % (P.str(8), *B4_P))
    # ---------------------------------------------------------------- B.5
    dp, dc = v.load("B5_plant_dd2"), v.load("T1_m12")
    if dp is None or dc is None:
        v.put("B.5", "MISSING", "")
    elif not run_ok(dp) or not dp["plants"].get("dd2") or dp["results"].get("e_D") is None:
        v.put("B.5", "VOID", "planted run incomplete (L.4)")
    else:
        okp = bool(arb(dp["results"]["e_D"]).upper() < a(B5_ED).lower())
        okc = run_ok(dc) and dc["results"].get("e_D") is not None and bool(arb(dc["results"]["e_D"]).lower() >= a(B5_ED).upper())
        v.put("B.5", "PASS" if okp and okc else "FAIL", "planted e_D=%s; correct e_D=%s" % (arb(dp["results"]["e_D"]).str(6),
              arb(dc["results"]["e_D"]).str(6) if dc["results"].get("e_D") else None))
    # ---------------------------------------------------------------- B.6
    dp, dc = v.load("B6_plant_theta0"), v.load("T1_m12")
    if dp is None or dc is None:
        v.put("B.6", "MISSING", "")
    elif not run_ok(dp) or not dp["plants"].get("theta0"):
        v.put("B.6", "VOID", "planted run incomplete (L.4)")
    else:
        cc_, cp = cell(dc, 383), cell(dp, 383)
        okt = in_window(dc["consts"]["theta_m"], *B6_THETA)
        okc = cc_ is not None and cc_.get("Th") is not None and bool(arb(cc_["Th"]).lower() >= a(B6_TH).upper())
        okp = cp is not None and cp.get("Th") is not None and bool(arb(cp["Th"]).upper() < a(B6_TH).lower())
        v.put("B.6", "PASS" if okt and okc and okp else "FAIL", "theta_12=%s Th(383)=%s planted Th=%s" % (
            arb(dc["consts"]["theta_m"]).str(12), arb(cc_["Th"]).str(8) if cc_ and cc_.get("Th") else None,
            arb(cp["Th"]).str(8) if cp and cp.get("Th") else None))
    # ---------------------------------------------------------------- B.7
    dp, dc = v.load("B7_plant_tail"), v.load("ENV_m064")
    if dp is None or dc is None:
        v.put("B.7", "MISSING", "")
    elif not run_ok(dp) or not dp["plants"].get("tail_rule_broken"):
        v.put("B.7", "VOID", "planted run incomplete (L.4)")
    else:
        cp = cell(dp, 383)
        okp = (cp is not None and cp.get("S0") is not None and bool(arb(cp["S0"]).lower() > a(B7_LO).upper())
               and dp["inputs"]["m"] == 64 and dp["inputs"]["x_c"] == 2 and dp["inputs"]["N0"] == 200 and dp["inputs"]["method"] == "U")
        okc = run_ok(dc) and dc["results"].get("S0max") is not None and bool(arb(dc["results"]["S0max"]).upper() < a(B7_UP).lower())
        v.put("B.7", "PASS" if okp and okc else "FAIL", "planted S0(383)=%s; correct S0max=%s" % (arb(cp["S0"]).str(6) if cp and cp.get("S0") else None,
              arb(dc["results"]["S0max"]).str(6) if dc["results"].get("S0max") else None))
    # ---------------------------------------------------------------- F
    d = v.load("F")
    if d is None:
        v.put("F", "MISSING", "")
    else:
        ok = run_ok(d) and all(d[k]["pass"] for k in ("F1", "F2", "F3", "F4", "F5"))
        v.put("F", "PASS" if ok else "FAIL", "F.1-F.5")
    # ---------------------------------------------------------------- C rows, C.max
    t1 = {}
    for m in range(1, 17):
        d = v.load("T1_m%02d" % m)
        t1[m] = d
        st, det = row_checks(d, m, 17, *C_ROWS[m], C_PWIN, v)
        v.put("C m=%d" % m, st, det)
    t1_gate = upstream(v, ["C m=%d" % m for m in range(1, 17)])
    if t1_gate:
        v.put("C.max", t1_gate, "depends on C rows: %s" % upstream_detail(v, ["C m=%d" % m for m in range(1, 17)]))
    else:
      try:
        cv = {m: arb(t1[m]["results"]["cval"]) for m in range(1, 17)}
        ups = {m: arb(cv[m].upper()) for m in cv}
        mx = max(ups, key=lambda m: ups[m])
        ok = mx == 1 and bool(ups[1] < a(C_MAX).lower()) and all(bool(cv[m + 1].upper() < cv[m].lower()) for m in range(1, 16))
        v.put("C.max", "PASS" if ok else "FAIL", "argmax m=%d UP=%s" % (mx, ups[mx].str(10)))
      except Exception as ex:
        v.put("C.max", "FAIL", "not computable: %r" % ex)
    # ---------------------------------------------------------------- table 3
    for m in range(3, 17):
        d = v.load("T3_m%02d" % m)
        st, det = row_checks(d, m, 12, *E_ROWS[m], E_PWIN, v)
        v.put("E m=%d" % m, st, det)
    # ---------------------------------------------------------------- D.0 (recomputed here from the literals)
    bad = []
    pairs = set()
    for m in range(17, 281):
        bl = [b for b in D_BLOCKS if b[0] <= m <= b[1]]
        if len(bl) != 1:
            bad.append(m)
            continue
        cl = "odd" if m % 2 else ("0mod4" if m % 4 == 0 else "2mod4")
        mK = bl[0][3][cl]
        if not (mK >= m and mK % 2 == m % 2 and (m % 2 == 1 or mK % 4 == m % 4)):
            bad.append(m)
        pairs.add((bl[0][0], cl))
    v.put("D.0", "PASS" if not bad and len(pairs) == 21 else "FAIL", "264 degrees, %d pairs, bad=%r" % (len(pairs), bad))
    # ---------------------------------------------------------------- D blocks, named degrees, staircase
    pd = v.load("D_perdegree")
    cvals = {}
    block_ok = {}
    for (b0, b1, Bud, envs) in D_BLOCKS:
        f = []
        miss = []
        for cl, mK in envs.items():
            e = v.load("ENV_m%03d" % mK)
            if e is None:
                miss.append("env %d missing" % mK)
                continue
            if v.plants(e):
                f.append("env %d plants %r" % (mK, v.plants(e)))
            r = e.get("results", {})
            xc, N0 = (2, 200) if mK <= 32 else (4, 20000)
            if not (run_ok(e) and e["K"]["all_pass"] and e["D0"]["pass"] and r.get("G1_all_cells") and r.get("D1_all_cells")
                    and e["inputs"]["x_c"] == xc and e["inputs"]["N0"] == N0 and e["inputs"]["method"] == "U" and e["inputs"]["route"] == "B"
                    and e["inputs"].get("cell_subset") is None and e["inputs"]["m"] == mK):
                f.append("env %d checks" % mK)
            for key in ("e_G", "e_D"):
                if r.get(key) is None or not radius_ok(r[key]):
                    f.append("env %d radius %s" % (mK, key))
        if pd is None:
            miss.append("per-degree file missing")
        elif not run_ok(pd) or v.plants(pd):
            f.append("per-degree file incomplete or carries plants %r" % v.plants(pd))
        else:
            for m in range(b0, b1 + 1):
                r = pd["degrees"].get(str(m))
                if r is None or r.get("exception") or r.get("error"):
                    f.append("m=%d missing" % m)
                    continue
                mK = envs["odd" if m % 2 else ("0mod4" if m % 4 == 0 else "2mod4")]
                if r.get("env_mK") != mK:
                    f.append("m=%d wrong envelope" % m)
                g = []
                if not r.get("K1"):
                    g.append("K1")
                if not (r.get("rem0") and le_lit(r["rem0"], R0_MAX)):
                    g.append("R0")
                if not (r.get("e_L") and le_lit(r["e_L"], Bud)):
                    g.append("L1")
                if not (r.get("G0") and bool(arb(r["G0"]).lower() > 0)):
                    g.append("L2")
                for key in ("P", "e_L", "cval"):
                    if r.get(key) is not None and not radius_ok(r[key]):
                        g.append("radius " + key)
                if g:
                    f.append("m=%d %s" % (m, ",".join(g)))
                elif r.get("cval"):
                    cvals[m] = arb(r["cval"])
        block_ok[(b0, b1)] = not f and not miss
        v.put("D[%d,%d]" % (b0, b1), "FAIL" if f else ("MISSING" if miss else "PASS"),
              "Bud %s; %s" % (Bud, "; ".join(f + miss) if (f or miss) else "all degrees K1,R0,L1,L2"))
    for m, T in D_NAMED.items():
        ok = m in cvals and bool(cvals[m].upper() < a(T).lower())
        v.put("D m=%d" % m, "PASS" if ok else ("MISSING" if (pd is None and m not in cvals) else "FAIL"), "UP(cval)=%s < %s" % (arb(cvals[m].upper()).str(10) if m in cvals else None, T))
    f = []
    for (lo, T) in D_STAIR:
        rng = range(lo, 281)
        if not all(m in cvals for m in rng):
            f.append("[%d,280] incomplete" % lo)
            continue
        mx = max(rng, key=lambda m: cvals[m].upper())
        if not bool(cvals[mx].upper() < a(T).lower()):
            f.append("[%d,280] max %s at %d" % (lo, cvals[mx].str(8), mx))
    v.put("D.stair", "PASS" if not f else ("MISSING" if pd is None else "FAIL"), "; ".join(f) if f else "all six staircase lines")
    # ---------------------------------------------------------------- D.1, D.2, D.3, D.4
    f = []
    d1_gate = upstream(v, ["C m=%d" % m for m in range(1, 17)])
    try:
        if d1_gate:
            raise _Upstream()
        for ch in D1_CHAINS:
            for m, m2 in zip(ch[:-1], ch[1:]):
                for k in range(384):
                    c1, c2 = cell(t1[m], k), cell(t1[m2], k)
                    for key in ("EG", "ED"):
                        if not bool(arb(c1[key]).upper() <= (arb(arb(c2[key]).upper()) + a(ENV_EPS)).lower()):
                            f.append("%s %d->%d cell %d" % (key, m, m2, k))
    except _Upstream:
        pass
    except Exception as ex:
        f.append("not computable: %r" % ex)
    if d1_gate:
        v.put("D.1", d1_gate, "depends on table-1 runs: %s" % upstream_detail(v, ["C m=%d" % m for m in range(1, 17)]))
    else:
      v.put("D.1", "PASS" if not f else "FAIL", "; ".join(f) if f else "chains 4..16, 2..14, 1..15: every cell EG, ED nondecreasing")
    f = []
    miss = []
    for m in D2_DEG:
        d = v.load("D2_m%03d" % m)
        bl = [b for b in D_BLOCKS if b[0] <= m <= b[1]][0]
        e = v.load("ENV_m%03d" % bl[3]["odd"])
        if d is None or e is None:
            miss.append("m=%d run or envelope missing" % m)
            continue
        if not run_ok(d) or v.plants(d):
            f.append("m=%d run incomplete or plants %r" % (m, v.plants(d)))
            continue
        for k in range(384):
            c, ce = cell(d, k), cell(e, k)
            for key in ("EG", "ED"):
                if c is None or ce is None or c.get(key) is None or ce.get(key) is None or not bool(
                        arb(c[key]).upper() <= (arb(arb(ce[key]).upper()) + a(ENV_EPS)).lower()):
                    f.append("m=%d %s cell %d" % (m, key, k))
    v.put("D.2", "FAIL" if f else ("MISSING" if miss else "PASS"), "; ".join(f + miss) if (f or miss) else "7 off-end runs below their odd envelopes in every cell")
    if t1.get(16) is None or t1.get(4) is None:
        v.put("D.3", "MISSING", "table-1 runs m=4 and/or m=16 absent")
    else:
      try:
        c16, c4 = cell(t1[16], 383), cell(t1[4], 383)
        wrong = bool(arb(c16["ED"]).upper() <= (arb(arb(c4["ED"]).upper()) + a(ENV_EPS)).lower())
        v.put("D.3", "PASS" if not wrong else "FAIL", "wrong-direction check (flag D3_wrong_direction) UP(ED_383(16)) <= UP(ED_383(4)) is %s (must be False)" % wrong)
      except Exception as ex:
        v.put("D.3", "VOID", "not computable: %r" % ex)
    if pd is None or "P_1_300" not in pd:
        v.put("D.4", "MISSING", "")
    else:
        Ps = pd["P_1_300"]
        bad = [m for m in range(1, 300) if not bool(arb(Ps[str(m + 1)]).lower() > arb(Ps[str(m)]).upper())]
        v.put("D.4", "PASS" if not bad else "FAIL", "LO(P_{m+1}) > UP(P_m), m=1..299" + ("" if not bad else " FAILED %r" % bad))
    # ---------------------------------------------------------------- verdict lines
    if v.sha_bad:
        print("INSTRUMENT sha mismatch in: %s" % ", ".join(v.sha_bad))
    S_ = lambda k: v.items.get(k, ("MISSING", ""))[0]
    instr = all(S_(k) == "PASS" for k in ("A.0", "A.1", "A.2a", "A.3", "A.4", "A.5", "A.6")) and not v.sha_bad
    bs = all(S_(k) == "PASS" for k in ("B.1", "B.2", "B.3", "B.4", "B.5", "B.6", "B.7"))
    f_ok = S_("F") == "PASS"
    t1_ok = instr and bs and f_ok and all(S_("C m=%d" % m) == "PASS" for m in range(1, 17)) and S_("C.max") == "PASS"
    t2_ok = (instr and bs and f_ok and all(S_(k) == "PASS" for k in ("D.0", "D.1", "D.2", "D.3", "D.4", "D.stair"))
             and all(S_("D[%d,%d]" % (b[0], b[1])) == "PASS" for b in D_BLOCKS) and all(S_("D m=%d" % m) == "PASS" for m in D_NAMED))
    t3_ok = instr and bs and f_ok and all(S_("E m=%d" % m) == "PASS" for m in range(3, 17))
    lines = {"INSTRUMENT (A except A.2b; sha)": instr, "B items behave as stated": bs, "TABLE 1": t1_ok, "TABLE 2": t2_ok, "TABLE 3": t3_ok,
             "A.2b (separate prediction)": S_("A.2b") == "PASS"}
    # which items each line rests on (to name a not-HOLD line by its cause: FAIL beats VOID beats REFUSED beats MISSING)
    A_ITEMS = ["A.0", "A.1", "A.2a", "A.3", "A.4", "A.5", "A.6"]
    B_ITEMS = ["B.1", "B.2", "B.3", "B.4", "B.5", "B.6", "B.7"]
    base = A_ITEMS + B_ITEMS + ["F"]
    deps = {"INSTRUMENT (A except A.2b; sha)": A_ITEMS, "B items behave as stated": B_ITEMS,
            "TABLE 1": base + ["C m=%d" % m for m in range(1, 17)] + ["C.max"],
            "TABLE 2": base + ["D.0", "D.1", "D.2", "D.3", "D.4", "D.stair"] + ["D[%d,%d]" % (b[0], b[1]) for b in D_BLOCKS] + ["D m=%d" % m for m in D_NAMED],
            "TABLE 3": base + ["E m=%d" % m for m in range(3, 17)], "A.2b (separate prediction)": ["A.2b"]}

    def word(k, ok):
        if ok:
            return "HOLD" if k.startswith("TABLE") else "PASS"
        sts = set(S_(i) for i in deps[k])
        if "FAIL" in sts or (k.startswith("INSTRUMENT") and v.sha_bad):
            return "FAILED" if k.startswith("TABLE") else "FAIL"
        for w in ("VOID", "REFUSED", "MISSING"):
            if w in sts:
                return w     # a REFUSED (planted) row is never counted as FAIL; the line simply cannot HOLD
        return "FAILED" if k.startswith("TABLE") else "FAIL"
    words = {k: word(k, ok) for k, ok in lines.items()}
    print("-" * 80)
    for k in lines:
        print("%-40s %s" % (k, words[k]))
    out = {"instrument_sha256": v.sha, "allow_dev": allow_dev, "sha_mismatch": v.sha_bad,
           "items": {k: {"status": s, "detail": dt} for k, (s, dt) in v.items.items()},
           "verdict_lines": {k: bool(x) for k, x in lines.items()}, "verdict_words": words,
           "status_counts": {s: sum(1 for (st_, _) in v.items.values() if st_ == s) for s in ("PASS", "FAIL", "REFUSED", "VOID", "MISSING")}}
    json.dump(out, open(os.path.join(outdir, "verdict_symm.json"), "w"), indent=1)
    return out


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="SYMM verdict (CC-SPEC-SYMM-v3 section K)")
    ap.add_argument("--outdir", type=str, required=True)
    ap.add_argument("--allow-dev", action="store_true", help="demo only: ignore the DEV flag (never used for a scored verdict)")
    ap.add_argument("--dry", action="store_true")
    a_ = ap.parse_args()
    if a_.dry:
        print("DRY OK verdict_symm outdir=%s sha=%s" % (a_.outdir, current_sha()))
        raise SystemExit(0)
    main(a_.outdir, a_.allow_dev)
