#!/usr/bin/env python
"""build_data.py -- every printed number of the per-degree data and the README / paper tables, written from the result files.

Sources (all shipped under reproduce/, written by the sealed runs):
  reproduce/symm/cc/runs/main/final.log            scored verdict log of the degree-by-degree run (m = 1..16, table 3, B.2)
  reproduce/symm/cc/runs/main/D_perdegree.json     per-degree balls, m = 17..280, height 17
  reproduce/zero/cc/runs/t1/verdict_zero_t1.json   the broken-ceiling test (m = 320 and 453 at raised heights)
  reproduce/zero/t2/runs/t2/units/T2_table.json    per-degree balls, m = 281..20000, rising height
  reproduce/zero/t2/runs/t2/verdict_zero_t2.json   the rate test verdict

A stored ball "[mid +/- rad]" is read as the exact interval [mid - rad, mid + rad] (Python Decimal, 80 digits). Asserts:
  * every printed UPPER value (a bound on c_m, e_L, the rate ratio) is >= the upper end of its ball;
  * every printed LOWER value (the law 2 log2(m)/m, a failing S0) is <= the lower end of its ball / exact value;
  * for every m in 2..20000 the printed bound on c_m is strictly below the printed lower value of 2 log2(m)/m;
  * every degree 1..20000 appears exactly once.
Writes data/delta_powers_c.csv (one row per degree), data/headline.json (every headline number, its source and its check)
and the tables between  <!-- build_data:BEGIN name --> ... <!-- build_data:END name -->  in README.md and paper.md.

Usage (from anywhere, Python 3.11, standard library only):
    python tools/build_data.py           write
    python tools/build_data.py --check   exit 0 only if the shipped files already hold exactly what would be written
"""
import json
import os
import re
import sys
from decimal import Decimal, getcontext, ROUND_CEILING, ROUND_FLOOR
from fractions import Fraction

getcontext().prec = 80
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BALL = re.compile(r'\[\s*([-+0-9.e]+)\s*\+/-\s*([0-9.e+-]+)\s*\]')
SRC_FL = "reproduce/symm/cc/runs/main/final.log"
SRC_D = "reproduce/symm/cc/runs/main/D_perdegree.json"
SRC_T1 = "reproduce/zero/cc/runs/t1/verdict_zero_t1.json"
SRC_T2 = "reproduce/zero/t2/runs/t2/units/T2_table.json"
SRC_V2 = "reproduce/zero/t2/runs/t2/verdict_zero_t2.json"
LN2 = Decimal(2).ln()
CHECKS = []


def path(rel):
    return os.path.join(ROOT, rel)


def load(rel):
    with open(path(rel), encoding="utf-8") as f:
        return json.load(f)


def ball(s):
    m = BALL.search(s)
    if not m:
        raise ValueError("not a ball: %r" % s)
    mid, rad = Decimal(m.group(1)), Decimal(m.group(2))
    return mid - rad, mid + rad


def rnd(x, sig, mode):
    e = x.adjusted()
    q = Decimal(1).scaleb(e - sig + 1)
    v = x.quantize(q, rounding=mode)
    s = format(v, "f")
    return s


def up(x, sig):
    return rnd(x, sig, ROUND_CEILING)


def down(x, sig):
    return rnd(x, sig, ROUND_FLOOR)


def bound(b, sig, what, src):
    s = up(b[1], sig)
    assert Decimal(s) >= b[1], (what, s, b)
    CHECKS.append(dict(what=what, printed=s, kind="upper bound >= ball upper end", source=src))
    return s


def lower(b, sig, what, src):
    s = down(b[0], sig)
    assert Decimal(s) <= b[0], (what, s, b)
    CHECKS.append(dict(what=what, printed=s, kind="lower value <= ball lower end", source=src))
    return s


def trunc(b, sig, what, src):
    """Truncation printed with '...': the whole ball lies in [t, t + one unit in the last digit)."""
    lo, hi = b
    e = lo.adjusted()
    q = Decimal(1).scaleb(e - sig + 1)
    t = lo.quantize(q, rounding=ROUND_FLOOR)
    assert t <= lo and hi < t + q, (what, t, lo, hi)
    s = format(t, "f") + "..."
    CHECKS.append(dict(what=what, printed=s, kind="truncation shared by the whole ball", source=src))
    return s


def law(m):
    """2 log2(m)/m as an interval [lo, hi] (Decimal ln at 80 digits; a 1e-70 relative pad covers its rounding)."""
    if m & (m - 1) == 0:                     # m a power of 2: the law is the exact rational 2k/m
        v = Decimal(2 * (m.bit_length() - 1)) / m
        return v, v
    v = 2 * Decimal(m).ln() / LN2 / m
    pad = abs(v) * Decimal("1e-70")
    return v - pad, v + pad


def fmt_h(fr):
    fr = Fraction(fr)
    return str(fr.numerator) if fr.denominator == 1 else "%d/%d" % (fr.numerator, fr.denominator)


# ------------------------------------------------------------------------------------------------ read
def read_rows():
    rows = {}
    fl = open(path(SRC_FL), encoding="utf-8").read()
    t3 = {}
    for line in fl.splitlines():
        mm = re.match(r'^(C|E) m=(\d+)\s+PASS\s+P=(\[[^\]]+\]) e_L=(\[[^\]]+\]) \(Bud ([0-9.]+)\) cval=(\[[^\]]+\]) \(T ([0-9.]+)\)', line)
        if not mm:
            continue
        kind, m = mm.group(1), int(mm.group(2))
        rec = dict(m=m, P=ball(mm.group(3)), eL=ball(mm.group(4)), bud=mm.group(5), c=ball(mm.group(6)), T=mm.group(7))
        if kind == "C":
            rec.update(eta0="17", src=SRC_FL + " (C m=%d)" % m)
            rows[m] = rec
        else:
            t3[m] = rec
    DD = load(SRC_D)
    for m in list(rows):
        rows[m]["P"] = ball(DD["P_1_300"][str(m)])
    D = DD["degrees"]
    for k, v in D.items():
        m = int(k)
        assert m not in rows
        assert v["K1"] and v["R0"] and v["L1"] and v["L2"], m
        rows[m] = dict(m=m, P=ball(v["P"]), eL=ball(v["e_L"]), bud=v["Bud"], c=ball(v["cval"]), eta0="17",
                       src=SRC_D + " (degrees.%d)" % m)
    T2 = load(SRC_T2)
    assert T2["all_ok"] and T2["coverage"]["pass"] and not T2["exceptions"]
    for k, v in T2["rows"].items():
        m = int(k)
        assert m not in rows
        assert v["status_ok"] and v["L1"] and v["L3"], m
        rows[m] = dict(m=m, eL=ball(v["e_L"]), bud=T2["Bud"], c=ball(v["cval"]), eta0=v["eta0"], xc=v["x_c"],
                       rate=ball(v["rate"]), src=SRC_T2 + " (rows.%d)" % m)
    assert sorted(rows) == list(range(1, 20001)), "coverage"
    return rows, t3, fl, T2


# ------------------------------------------------------------------------------------------------ build
def build():
    global CHECKS
    CHECKS = []
    rows, t3, fl, T2 = read_rows()
    H = {}
    # per-degree CSV
    lines = ["m,degree,height_eta0,budget,c_m_upper,law_2log2m_over_m_lower,c_m_times_m_over_log2m_upper,source"]
    worst = (Decimal(0), None)
    worst_lo = (Decimal(0), None)
    for m in range(1, 20001):
        r = rows[m]
        cs = up(r["c"][1], 10)
        assert Decimal(cs) >= r["c"][1]
        if m >= 2:
            lw = law(m)
            ls = down(lw[0], 10)
            assert Decimal(ls) <= lw[0]
            assert Decimal(cs) < Decimal(ls), ("rate law fails at", m, cs, ls)
            ratio_hi = r["c"][1] * m * LN2 / Decimal(m).ln() * (1 + Decimal("1e-70"))
            rs = up(ratio_hi, 8)
            if ratio_hi > worst[0]:
                worst = (ratio_hi, m)
            if m <= 280 and ratio_hi > worst_lo[0]:
                worst_lo = (ratio_hi, m)
        else:
            ls, rs = "", ""
        lines.append("%d,%d,%s,%s,%s,%s,%s,%s" % (m, m + 1, r["eta0"], r["bud"], cs, ls, rs, r["src"].split(" (")[0]))
    CHECKS.append(dict(what="c_m for m = 1..20000 (data/delta_powers_c.csv)", printed="20000 rows, 10 significant digits",
                       kind="each printed c_m_upper >= ball upper end; each < printed law lower value for m >= 2",
                       source="%s, %s, %s" % (SRC_FL, SRC_D, SRC_T2)))
    csv = "\n".join(lines) + "\n"

    # headline numbers
    def put(key, val, note):
        H[key] = dict(value=val, note=note)

    put("c_1", bound(rows[1]["c"], 10, "c_1 (Delta)", rows[1]["src"]), "Delta itself, height 17")
    put("T_1", rows[1]["T"], "sealed threshold at m = 1")
    assert Decimal(rows[1]["T"]) > rows[1]["c"][1]
    for m in (2, 12, 16, 280):
        put("c_%d" % m, bound(rows[m]["c"], 10, "c_%d" % m, rows[m]["src"]), "height 17")
    put("c_20000", bound(rows[20000]["c"], 6, "c_20000", rows[20000]["src"]), "height 30")
    rm = ball(T2["rate_max"])
    rmax = bound(rm, 8, "max c_m m/log2(m), m = 281..20000", SRC_T2 + " (rate_max)")
    put("rate_max_281_20000", rmax, "max over m = 281..20000 of c_m m / log2 m")
    assert worst[1] == 19483 and Decimal(up(worst[0], 8)) == Decimal(rmax), (worst, rmax)
    put("rate_argmax", worst[1], "degree where the maximum is reached (recomputed from the rows)")
    put("rate_max_2_280", up(worst_lo[0], 5), "max over m = 2..280 of c_m m / log2 m (height 17)")
    put("rate_argmax_2_280", worst_lo[1], "")
    CHECKS.append(dict(what="max c_m m/log2 m on 2..280", printed=up(worst_lo[0], 5), kind="upper bound", source=SRC_FL + ", " + SRC_D))
    # staircase lines at height 17
    stair = []
    for a in (17, 32, 64, 100, 160, 201):
        mx = max(rows[m]["c"][1] for m in range(a, 281))
        s = up(mx, 5)
        CHECKS.append(dict(what="max c_m, %d <= m <= 280" % a, printed=s, kind="upper bound", source=SRC_D))
        stair.append((a, s))
    put("staircase", stair, "c_m < value for a <= m <= 280 (height 17)")
    # route-A / height-17 failure at m = 320 (B.2)
    b2 = re.search(r'^B\.2\s+PASS\s+m=320 K=True cell 383 S0=(\[[^\]]+\])', fl, re.M)
    s0_320 = lower(ball(b2.group(1)), 5, "S0 at m = 320, height 17 (must exceed 1)", SRC_FL + " (B.2)")
    assert Decimal(s0_320) > 1
    put("S0_320_h17_lower", s0_320, "height 17 fails at m = 320: S0 > 1")
    # broken ceiling (ZERO-T1)
    V1 = load(SRC_T1)
    assert V1["overall"] == "HOLD"
    wall = []
    for item, m, h in (("Z1", 320, "19"), ("Z3", 320, "35/2"), ("Z4", 320, "513/20"), ("Z2", 453, "20")):
        d = V1["items"][item]
        assert d["status"] == "PASS"
        c = ball(re.search(r'UP\(cval\)=(\[[^\]]+\])', d["detail"]).group(1))
        bud = re.search(r'Bud=(\S+):', d["detail"]).group(1)
        assert ("m=%d eta0=%s " % (m, h)) in d["detail"]
        wall.append(dict(m=m, height=h, budget=bud, c=bound(c, 7, "c_%d at height %s" % (m, h), SRC_T1 + " (%s)" % item),
                         result="bound holds"))
    for item, m, h, cell in (("N1", 320, "17", "cell 383"), ("N3", 453, "17", "cell 383"), ("N2", 453, "35/2", "cell 0")):
        d = V1["items"][item]
        assert d["status"] == "PASS"
        s0 = ball(re.search(cell + r' LO\(S0\)=(\[[^\]]+\])', d["detail"]).group(1))
        s = lower(s0, 5, "S0 at m = %d, height %s" % (m, h), SRC_T1 + " (%s)" % item)
        assert Decimal(s) > 1
        wall.append(dict(m=m, height=h, budget="", c="", result="method stops: S0 >= %s > 1" % s))
    put("wall", wall, "ZERO-T1: same engine, same lemma, raised height")
    V2 = load(SRC_V2)
    assert V2["overall"] == "HOLD" and all(v["status"] == "PASS" for v in V2["items"].values())
    put("n_degrees_281_20000", T2["n_rows"], "")
    put("n_units", T2["coverage"]["n_units"], "")
    # table 3 (height 12)
    t3o = {}
    for m, r in sorted(t3.items()):
        t3o[m] = bound(r["c"], 10, "c_%d at height 12" % m, SRC_FL + " (E m=%d)" % m)
        assert Decimal(r["T"]) > r["c"][1]
    put("table3", t3o, "height 12, m = 3..16")
    headline = dict(note="Every printed headline number, written by tools/build_data.py from the result files; see 'checks'.",
                    values=H, checks=CHECKS)

    # ---------------------------------------------------------------- tables
    def ladder_row(m):
        r = rows[m]
        lw = "-" if m == 1 else down(law(m)[0], 5)
        rt = "-" if m == 1 else up(r["c"][1] * m * LN2 / Decimal(m).ln() * (1 + Decimal("1e-70")), 4)
        return "| %d | %d | %s | %s | %s | %s |" % (m, m + 1, r["eta0"], up(r["c"][1], 6), lw, rt)

    hdr = ("| m | degree m + 1 | height | proved bound on Lambda(Sym^m Delta) | 2 log2(m)/m | c_m m / log2 m |\n"
           "|---|---|---|---|---|---|")
    pick = [1, 2, 16, 17, 64, 100, 280, 281, 320, 453, 1000, 2000, 5000, 10000, 19483, 20000]
    ladder = hdr + "\n" + "\n".join(ladder_row(m) for m in pick) + "\n"
    wall_t = ("| m | height | budget | result |\n|---|---|---|---|\n" +
              "\n".join("| %d | %s | %s | %s |" % (w["m"], w["height"], w["budget"] or "-",
                                                    ("Lambda <= " + w["c"]) if w["c"] else w["result"])
                        for w in sorted(wall, key=lambda w: (w["m"], Fraction(w["height"])))) + "\n")
    t1 = ["| m | degree | P_m (height 17) | budget | e_L (upper) | bound c_m, height 17 | sealed threshold | bound c_m, height 12 |",
          "|---|---|---|---|---|---|---|---|"]
    for m in range(1, 17):
        r = rows[m]
        t1.append("| %d | %d | %s | %s | %s | %s | %s | %s |" % (
            m, m + 1, trunc(r["P"], 9, "P_%d" % m, r["src"]), r["bud"], bound(r["eL"], 5, "e_L(%d)" % m, r["src"]),
            bound(r["c"], 10, "c_%d" % m, r["src"]), r["T"], t3o.get(m, "-")))
    table1 = "\n".join(t1) + "\n"
    st = ["| degrees | budget | proved: Lambda(Sym^m Delta) < |", "|---|---|---|"]
    blocks = [(17, 32), (33, 64), (65, 100), (101, 160), (161, 200), (201, 250), (251, 280)]
    for a, b in blocks:
        mx = max(rows[m]["c"][1] for m in range(a, b + 1))
        st.append("| %d-%d | %s | %s |" % (a, b, rows[a]["bud"], up(mx, 5)))
    stair_t = "\n".join(st) + "\n"
    return csv, headline, dict(ladder=ladder, wall=wall_t, table1=table1, blocks=stair_t)


def fill(text, name, body):
    pat = re.compile(r'(<!-- build_data:BEGIN %s -->\n)(.*?)(<!-- build_data:END %s -->)' % (name, name), re.S)
    if not pat.search(text):
        return text
    return pat.sub(lambda mm: mm.group(1) + "\n" + body + "\n" + mm.group(3), text)


def main():
    check = "--check" in sys.argv[1:]
    csv, headline, tables = build()
    out = {"data/delta_powers_c.csv": csv, "data/headline.json": json.dumps(headline, indent=1) + "\n"}
    for doc in ("README.md", "paper.md"):
        p = path(doc)
        if os.path.exists(p):
            t = open(p, encoding="utf-8").read()
            for k, v in tables.items():
                t = fill(t, k, v)
            out[doc] = t
    bad = 0
    for rel, txt in out.items():
        p = path(rel)
        if check:
            old = open(p, encoding="utf-8", newline="").read() if os.path.exists(p) else None
            ok = old == txt
            bad += not ok
            print("%s %s" % ("OK  " if ok else "DIFF", rel))
        else:
            os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
            with open(p, "w", encoding="utf-8", newline="") as f:
                f.write(txt)
            print("wrote", rel)
    print("build_data: %d checks, every assert passed%s" % (len(headline["checks"]), "" if not check else
          ("; files match" if not bad else "; %d file(s) differ" % bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
