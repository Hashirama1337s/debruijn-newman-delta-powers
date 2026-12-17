# symm_tables.py -- SYMM build seat. Drivers for tables 1, 2 (envelopes, D.0, D.2, per-degree arithmetic, D.4 data) and 3 of
# CC-SPEC-SYMM-v3.md sections C, D, E. Every run is method U (section 1 method rule) with the tail rule of section 1.
#   --what T1 | T3 | ENV_2_200 | ENV_4_20000 | D2_2_200 | D2_4_20000 | PERDEGREE | AFTER_STRETCH
#   --outdir DIR; --dev labels outputs DEV; --dry parses, imports, checks D.0 and exits.
# Per-degree arithmetic (section D): no integrals; for each m, the closed forms of degree m and the envelope's per-cell EG, ED, gA, JH, JF
# (read back from the envelope JSON as ball strings; a ball read back contains the stored value, so every bound stays an upper bound).
import sys, os, json, time, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import symm_engine as SE  # noqa: E402
from flint import arb, fmpq  # noqa: E402

T1 = {1: ("0.01", "0.49201"), 2: ("0.01", "0.48494"), 3: ("0.01", "0.47352"), 4: ("0.02", "0.46553"), 5: ("0.02", "0.45271"),
      6: ("0.02", "0.44332"), 7: ("0.02", "0.43135"), 8: ("0.03", "0.42267"), 9: ("0.03", "0.41067"), 10: ("0.03", "0.40169"),
      11: ("0.03", "0.39095"), 12: ("0.04", "0.38296"), 13: ("0.04", "0.37255"), 14: ("0.04", "0.36460"), 15: ("0.04", "0.35537"),
      16: ("0.04", "0.34831")}
T3 = {3: ("0.06", "0.47141"), 4: ("0.08", "0.46228"), 5: ("0.10", "0.44447"), 6: ("0.12", "0.43325"), 7: ("0.14", "0.41750"),
      8: ("0.17", "0.40765"), 9: ("0.18", "0.39195"), 10: ("0.21", "0.38172"), 11: ("0.23", "0.36846"), 12: ("0.27", "0.35981"),
      13: ("0.29", "0.34709"), 14: ("0.33", "0.33849"), 15: ("0.36", "0.32775"), 16: ("0.41", "0.32050")}
BLOCKS = [(17, 32, "0.10", {"odd": 31, "0mod4": 32, "2mod4": 30}),
          (33, 64, "0.20", {"odd": 63, "0mod4": 64, "2mod4": 62}),
          (65, 100, "0.40", {"odd": 99, "0mod4": 100, "2mod4": 98}),
          (101, 160, "1.0", {"odd": 159, "0mod4": 160, "2mod4": 158}),
          (161, 200, "1.8", {"odd": 199, "0mod4": 200, "2mod4": 198}),
          (201, 250, "6.0", {"odd": 249, "0mod4": 248, "2mod4": 250}),
          (251, 280, "20", {"odd": 279, "0mod4": 280, "2mod4": 278})]
STRETCH = (281, 300, "150", {"odd": 299, "0mod4": 300, "2mod4": 298})
D2_DEGREES = [17, 33, 65, 101, 161, 201, 251]


def klass(m):
    return "odd" if m % 2 else ("0mod4" if m % 4 == 0 else "2mod4")


def coverage():
    """D.0, exact integer check."""
    assigned = {}
    bad = []
    for m in range(17, 281):
        blks = [b for b in BLOCKS if b[0] <= m <= b[1]]
        if len(blks) != 1:
            bad.append((m, "blocks=%d" % len(blks)))
            continue
        b = blks[0]
        cl = klass(m)
        mK = b[3].get(cl)
        ok = mK is not None and mK >= m and mK % 2 == m % 2 and (m % 2 == 1 or mK % 4 == m % 4) and b[0] <= mK <= b[1]
        if not ok:
            bad.append((m, "pair"))
        assigned[m] = (b[0], cl, mK)
    pairs = {}
    for m, (b0, cl, mK) in assigned.items():
        pairs.setdefault((b0, cl), []).append(m)
    out = {"n_degrees": len(assigned), "n_pairs": len(pairs), "all_pairs_nonempty": all(len(v) > 0 for v in pairs.values()),
           "bad": bad, "tail_rule_consistent": all((b[0] <= 32) == (b[1] <= 32) for b in BLOCKS)}
    out["pass"] = (len(assigned) == 264 and len(pairs) == 21 and not bad and out["all_pairs_nonempty"] and out["tail_rule_consistent"])
    return out


def guard_stop(tag):
    g = os.environ.get("SYMM_GUARD_FILE")
    if g and os.path.exists(g):
        print("GUARD file present (%s): stopping before %s" % (g, tag), flush=True)
        return True
    return False


def run_one(fn, outdir, m, eta0, Bud, T, dev, extra_plants=None):
    xc, N0 = SE.tail_rule(m)
    pl = dict(extra_plants or {})
    if dev:
        pl["DEV"] = True
    t0 = time.time()
    try:
        r = SE.E(m, fmpq(eta0), xc, N0, "B", "U", plants=pl, Bud=Bud, T=T, label=fn)
    except Exception:
        r = {"label": fn, "exceptions": [{"where": fn, "tb": traceback.format_exc()}], "completed": False, "plants": pl}
    r["item_file"] = fn
    SE.write_json(r, os.path.join(outdir, fn + ".json"))
    res = r.get("results", {})
    print("RUN %s done %.0fs completed=%s G1=%s D1=%s R0=%s e_L=%s cval=%s" % (fn, time.time() - t0, r.get("completed"), res.get("G1_all_cells"),
          res.get("D1_all_cells"), res.get("R0"), res.get("e_L"), res.get("cval")), flush=True)


def env_list(which):
    out = []
    for b in BLOCKS:
        two = b[1] <= 32
        if (which == "2_200") == two:
            for cl in ("odd", "0mod4", "2mod4"):
                out.append(b[3][cl])
    return out


# ------------------------------------------------------------------------------------------------ per-degree arithmetic
def load_env(outdir, mK, prefix="ENV"):
    return json.load(open(os.path.join(outdir, "%s_m%03d.json" % (prefix, mK))))


def per_degree(m, env, Bud):
    """section D per-degree arithmetic for degree m against envelope JSON env."""
    xc, N0 = SE.tail_rule(m)
    st = SE.setup(m, 17, xc, N0, "B", "U")
    K = SE.kchecks(st)
    cf = SE.closed_forms(st)
    r = {"m": m, "P": SE.S(st.P), "p1": SE.S(st.p1), "K1": K["K1"]["pass"], "theta_m": SE.S(st.theta_m), "env_mK": env["inputs"]["m"]}
    eres = env.get("results", {})
    if not (env.get("completed") and eres.get("G1_all_cells") and eres.get("D1_all_cells") and env.get("K", {}).get("all_pass")
            and env.get("D0", {}).get("pass")):
        r["error"] = "envelope run not usable"
        return r
    rem0 = arb(0)
    cells = env["cells"] + [dict(env["blockS"], k="S", tl=None, th=None)]
    for c in cells:
        if c.get("k") == "S":
            tl = th = arb(1) / 128
            twot = arb(256)
        else:
            tl, th = arb(c["tl"]), arb(c["th"])
            twot = 2 / tl
        Th, Ea1, Ea2, Eb, ER = SE.E_terms(st, cf, tl, th, twot, arb(c["EG"]), arb(c["ED"]), arb(c["gA"]), arb(c["JH0"]), arb(c["JH1"]),
                                          arb(c["JF0"]), arb(c["JF1"]))
        rem0 = rem0.max(SE.UP(ER))
    r["rem0"] = SE.S(rem0)
    r["R0"] = bool(rem0.upper() <= arb("1e-9"))
    eR = rem0 / (1 - rem0)
    eL = SE.UP(arb(eres["e_G"])) + SE.UP(arb(eres["e_D"])) + eR
    r["e_R"] = SE.S(eR)
    r["e_L"] = SE.S(eL)
    B = arb(Bud)
    r["L1"] = bool(eL.upper() <= B.lower())
    G0, cval = SE.pull(st.P, B, fmpq(17))
    r["G0"] = SE.S(G0)
    r["L2"] = bool(G0.lower() > 0)
    r["cval"] = SE.S(cval)
    return r


def perdegree(outdir, dev, stretch=False):
    comb, per = SE.instrument_sha()
    o = {"item": "INFO_stretch_perdegree" if stretch else "D_perdegree", "label": "DEV" if dev else None,
         "plants": ({"DEV": True} if dev else {}) | ({"INFO_unscored": True} if stretch else {}), "instrument_sha256": comb,
         "instrument_files_sha256": per, "versions": SE.versions(), "exceptions": [], "degrees": {}, "envelopes": {}}
    t0 = time.time()
    o["D0_coverage"] = coverage()
    blocks = [STRETCH] if stretch else BLOCKS
    prefix = "ENVX" if stretch else "ENV"
    for (b0, b1, Bud, envs) in blocks:
        for cl, mK in envs.items():
            try:
                env = load_env(outdir, mK, prefix)
                o["envelopes"]["%d-%d %s" % (b0, b1, cl)] = {"mK": mK, "file": "%s_m%03d.json" % (prefix, mK),
                                                             "instrument_sha256": env.get("instrument_sha256"), "plants": env.get("plants")}
            except Exception:
                o["exceptions"].append({"where": "load %d" % mK, "tb": traceback.format_exc()})
                continue
            for m in range(b0, b1 + 1):
                if klass(m) != cl:
                    continue
                try:
                    r = per_degree(m, env, Bud)
                    r["block"] = [b0, b1]
                    r["class"] = cl
                    r["Bud"] = Bud
                    o["degrees"][str(m)] = r
                except Exception:
                    o["degrees"][str(m)] = {"m": m, "exception": traceback.format_exc()}
                    o["exceptions"].append({"where": "m=%d" % m, "tb": o["degrees"][str(m)]["exception"]})
    if not stretch:
        Ps = {}
        for m in range(1, 301):
            P, p1 = SE.P_only(m, 17)
            Ps[str(m)] = SE.S(P)
        o["P_1_300"] = Ps
    o["seconds"] = round(time.time() - t0, 1)
    o["completed"] = not o["exceptions"]
    SE.write_json(o, os.path.join(outdir, o["item"] + ".json"))
    print("PERDEGREE done %.0fs completed=%s n=%d" % (time.time() - t0, o["completed"], len(o["degrees"])), flush=True)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="SYMM tables (CC-SPEC-SYMM-v3 C, D, E)")
    ap.add_argument("--what", type=str, required=True,
                    choices=["T1", "T3", "ENV_2_200", "ENV_4_20000", "D2_2_200", "D2_4_20000", "PERDEGREE", "AFTER_STRETCH"])
    ap.add_argument("--outdir", type=str, required=True)
    ap.add_argument("--dev", action="store_true")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    if a.dry:
        cv = coverage()
        print("DRY OK symm_tables what=%s outdir=%s D0=%s" % (a.what, a.outdir, cv["pass"]))
        raise SystemExit(0)
    w = a.what
    if w == "T1":
        for m in range(1, 17):
            if guard_stop("T1 m=%d" % m):
                break
            run_one("T1_m%02d" % m, a.outdir, m, 17, T1[m][0], T1[m][1], a.dev)
    elif w == "T3":
        for m in range(3, 17):
            if guard_stop("T3 m=%d" % m):
                break
            run_one("T3_m%02d" % m, a.outdir, m, 12, T3[m][0], T3[m][1], a.dev)
    elif w in ("ENV_2_200", "ENV_4_20000"):
        for mK in env_list(w[4:]):
            if guard_stop("ENV m=%d" % mK):
                break
            run_one("ENV_m%03d" % mK, a.outdir, mK, 17, None, None, a.dev)
    elif w in ("D2_2_200", "D2_4_20000"):
        for m in D2_DEGREES:
            if (m <= 32) != (w == "D2_2_200"):
                continue
            if guard_stop("D2 m=%d" % m):
                break
            run_one("D2_m%03d" % m, a.outdir, m, 17, None, None, a.dev)
    elif w == "PERDEGREE":
        perdegree(a.outdir, a.dev)
    elif w == "AFTER_STRETCH":
        for mK in (299, 300, 298):
            run_one("ENVX_m%03d" % mK, a.outdir, mK, 17, None, None, a.dev, extra_plants={"INFO_unscored": True})
        perdegree(a.outdir, a.dev, stretch=True)
