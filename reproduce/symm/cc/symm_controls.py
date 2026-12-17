# symm_controls.py -- SYMM build seat. Controls A.1-A.6, B.1-B.7 and the exact side checks F of CC-SPEC-SYMM-v3.md.
# Each item writes one JSON into --outdir; the verdict script scores them (it holds every threshold as a literal).
# Every item runs under its own exception capture (L.2); a must-fail item that raises is recorded with its traceback and the
# verdict scores it VOID (L.4). Plant flags (L.3) are written into each planted run's JSON by the engine.
#   --item NAME   one of: A1 A2 A3 A4 A5a A5b A6 B1 B2 B3 B4 B5 B6 B7 F  (or ALL in run order)
#   --after       the unscored follow-up runs (route A at m = 8; route B at m = 300..306)  -- run only after the verdict
#   --dev         label every output DEV (unscored); --dry: parse, import and run the trivial case only
# A.1 runs the sealed all-weight instrument (seal 4dc6ea6148) unchanged, as byte copies in a sandbox under --outdir, after checking every
# copy against its pin, so the sealed files and outputs in uni/ are never touched.
import sys, os, json, time, traceback, shutil, hashlib, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import symm_engine as SE  # noqa: E402
from flint import arb, acb, fmpq  # noqa: E402

UNI = os.path.normpath(os.path.join(HERE, "..", "..", "uni"))
PINS = {  # section I and the sealed all-weight run
    "cc/CC-SPEC-sealed.md": "40a43c57a8f382aa38c6aed2fb04f94c35c17efecd72291ed4c9c03dced51c8f",
    "proof/allk/CC-SPEC-ALLK.md": "b272b575ce8de31dc4164bd3483e93e9d56b66b6f3b9d0b480e89d2b63e5b7a6",
    "cc_allk/CC-SPEC-ALLK-sealed.md": "b272b575ce8de31dc4164bd3483e93e9d56b66b6f3b9d0b480e89d2b63e5b7a6",
    "cc/cc_run.py": "cff0af90adfa0d6ecda2efe8e19644a640ac5d343364c5c081961cc4e1e0678d",
    "cc_allk/cc_allk_run.py": "d6619cd1db4e0b1309eb6cbe5c93ac645ce6091528652850628c799138a75d0c",
}
MEMCAP = "<MEMCAP>"
PREF = ["0.80139265893964063866", "1.3133408171240037166", "2.1824580654142149216", "2.8346118456973806573", "3.9281320833272352474",
        "4.7810757682614531097", "5.9404214793642832502", "6.8454036166118881702", "8.1629998089054735714", "9.2172001600429146376",
        "10.55923799843455429", "11.631506354915614521", "13.103394076937752542", "14.300774735108152862", "15.776381548537370732",
        "16.973821780316580367"]


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def header(item, dev):
    comb, per = SE.instrument_sha()
    return {"item": item, "label": "DEV" if dev else None, "plants": ({"DEV": True} if dev else {}), "instrument_sha256": comb,
            "instrument_files_sha256": per, "versions": SE.versions(), "exceptions": []}


def run_E(*a, dev=False, plants=None, **k):
    pl = dict(plants or {})
    if dev:
        pl["DEV"] = True
    return SE.E(*a, plants=pl, **k)


# ------------------------------------------------------------------------------------------------ A.1
def item_A1(outdir, dev):
    o = header("A1", dev)
    box = os.path.abspath(os.path.join(outdir, "A1_sandbox"))
    try:
        if os.path.isdir(box):
            shutil.rmtree(box)
        os.makedirs(os.path.join(box, "cc"))
        os.makedirs(os.path.join(box, "cc_allk"))
        pin_ok = {}
        for rel, h in PINS.items():
            pin_ok[rel] = (sha(os.path.join(UNI, rel)) == h)
        o["pins_ok"] = pin_ok
        for rel in ("cc/cc_run.py", "cc/cc_results.json", "cc/CC-SPEC-sealed.md", "cc_allk/cc_allk_run.py", "cc_allk/CC-SPEC-ALLK-sealed.md",
                    "cc_allk/verdict_allk.py"):
            shutil.copyfile(os.path.join(UNI, rel), os.path.join(box, rel))
        copy_ok = {rel: sha(os.path.join(box, rel)) == h for rel, h in PINS.items() if not rel.startswith("proof/")}
        o["copies_match_pins"] = copy_ok
        if not (all(pin_ok.values()) and all(copy_ok.values())):
            raise RuntimeError("pin mismatch: %r %r" % (pin_ok, copy_ok))
        t0 = time.time()
        p = subprocess.run(["py", "-3.11", MEMCAP, "8", "py", "-3.11", os.path.join(box, "cc_allk", "cc_allk_run.py"), "--full"],
                           cwd=os.path.join(box, "cc_allk"), capture_output=True, text=True)
        o["run_stdout_tail"] = p.stdout[-3000:]
        o["run_stderr_tail"] = p.stderr[-3000:]
        o["run_seconds"] = round(time.time() - t0, 1)
        p2 = subprocess.run(["py", "-3.11", MEMCAP, "8", "py", "-3.11", os.path.join(box, "cc_allk", "verdict_allk.py"),
                             os.path.join(box, "cc_allk", "allk_results.json")], cwd=os.path.join(box, "cc_allk"), capture_output=True, text=True)
        o["verdict_stdout"] = p2.stdout
        res = json.load(open(os.path.join(box, "cc_allk", "allk_results.json")))
        o["sealed_flags"] = {k: res.get(k) for k in ("A_pass", "B_pass", "C_pass", "C_all_pass", "D_pass", "instrument_ok", "plant",
                                                      "instrument_sha256", "cc_run_sha_matches_pin")}
        o["c_12_1"] = res["cases"]["12,1"]["c"]
        o["verdict_overall_holds"] = "OVERALL HOLDS" in p2.stdout
        o["completed"] = True
    except Exception:
        o["exceptions"].append({"where": "A1", "tb": traceback.format_exc()})
        o["completed"] = False
    return o


# ------------------------------------------------------------------------------------------------ A.4
def item_A4(outdir, dev):
    o = header("A4", dev)
    rows = {}
    for m in range(1, 17):
        try:
            P, p1 = SE.P_only(m, 17)
            rows[str(m)] = {"P": SE.S(P), "Pref": PREF[m - 1], "absdiff": SE.S(abs(P - arb(PREF[m - 1])), 10)}
        except Exception:
            rows[str(m)] = {"exception": traceback.format_exc()}
            o["exceptions"].append({"where": "A4 m=%d" % m, "tb": rows[str(m)]["exception"]})
    o["rows"] = rows
    o["completed"] = not o["exceptions"]
    return o


# ------------------------------------------------------------------------------------------------ A.6
def scan_repsi1(abscissa):
    lo_min = None
    nneg = 0
    nnotpos = 0
    worst = None
    for i in range(3840):
        t = arb(arb(fmpq(2 * i + 1, 128)), arb(fmpq(1, 128)))      # closed cell [i/64, (i+1)/64]
        v = acb(arb(abscissa), t).polygamma(1).real
        if not (v.lower() > 0):
            nnotpos += 1
        if v.upper() < 0:
            nneg += 1
        if lo_min is None or v.lower() < lo_min:
            lo_min = arb(v.lower())
            worst = i
    return {"ncells": 3840, "min_LO": SE.S(lo_min, 12), "argmin_cell": worst, "n_cells_LO_not_positive": nnotpos, "n_cells_UP_negative": nneg}


def item_A6(outdir, dev):
    o = header("A6", dev)
    try:
        o["honest_3_4"] = scan_repsi1(fmpq(3, 4))
        x = fmpq(3, 4)
        o["exact_1_36"] = {"value": str(x - fmpq(1, 2) - 1 / (6 * x)), "equals_1_36": (x - fmpq(1, 2) - 1 / (6 * x)) == fmpq(1, 36),
                           "positive": (x - fmpq(1, 2) - 1 / (6 * x)) > 0}
        o["null_1_4"] = scan_repsi1(fmpq(1, 4))
        o["plants"]["A6_null_abscissa_1_4"] = True     # the null half of this item (L.3); the honest half is in honest_3_4
        o["completed"] = True
    except Exception:
        o["exceptions"].append({"where": "A6", "tb": traceback.format_exc()})
        o["completed"] = False
    return o


# ------------------------------------------------------------------------------------------------ B.3, B.4
def item_B3(outdir, dev):
    o = header("B3", dev)
    try:
        r = run_E(1, 5, 2, 200, "B", "Q", dev=dev, kchecks_only=True, label="B.3(a) K-checks at eta0 = 5")
        o["a"] = {"K1": r.get("K", {}).get("K1"), "completed": r.get("completed")}
    except Exception:
        o["exceptions"].append({"where": "B3a", "tb": traceback.format_exc()})
    try:
        P, p1 = SE.P_only(1, 5)
        G0, cval = SE.pull(P, arb(0), fmpq(5))
        o["b"] = {"plant_bypassK1": True, "P": SE.S(P), "G0": SE.S(G0), "L2_pass": bool(G0.lower() > 0), "completed": True}
        o["plants"]["bypassK1"] = True
    except Exception:
        o["exceptions"].append({"where": "B3b", "tb": traceback.format_exc()})
    o["completed"] = not o["exceptions"]
    return o


def item_B4(outdir, dev):
    o = header("B4", dev)
    try:
        P, p1 = SE.P_only(2, 17, {"nu_force": 0})
        o["plants"]["nu_force"] = 0
        o["P_planted"] = SE.S(P)
        P2, _ = SE.P_only(2, 17)
        o["P_correct_INFO"] = SE.S(P2)
        o["completed"] = True
    except Exception:
        o["exceptions"].append({"where": "B4", "tb": traceback.format_exc()})
        o["completed"] = False
    return o


# ------------------------------------------------------------------------------------------------ F
def item_F(outdir, dev):
    o = header("F", dev)
    try:
        two_pi = 2 * arb.pi()
        v = (arb(15) / 2).digamma() - two_pi.log()
        o["F1"] = {"psi(15/2)-log2pi": SE.S(v, 12), "pass": bool(v.lower() > 0)}
        f2 = {}
        ok2 = True
        for eta0, ms in ((17, list(range(1, 307)) + [320]), (12, list(range(3, 17)))):
            for m in ms:
                P, p1 = SE.P_only(m, eta0)
                h = arb((1 + fmpq(eta0)) / 2 + fmpq(1, 2))
                lhs = 2 * h * (1 - arb(p1.upper()) / 4)
                ok = bool(lhs.lower() >= (1 / h).upper())
                ok2 = ok2 and ok
                if not ok:
                    f2["%d,%d" % (m, eta0)] = SE.S(lhs, 10)
        o["F2"] = {"failures": f2, "pass": ok2, "cases": "eta0 = 17: m = 1..306, 320; eta0 = 12: m = 3..16"}
        ok3 = all(fmpq((m + 1) // 2, 2) + fmpq(1 if m % 2 == 0 else 0, 4) == fmpq(m + 1, 4) for m in range(1, 331))
        o["F3"] = {"pass": ok3, "range": "m = 1..330 (n_C = ceil(m/2), n_R = [m even])"}
        o["F4"] = {"pass": (17 ** 2 >= 5) and (12 ** 2 >= 5)}
        o["F5"] = {"pass": all(fmpq(e) >= (1 + fmpq(e)) / 2 + fmpq(1, 2) for e in (17, 12))}
        o["completed"] = True
    except Exception:
        o["exceptions"].append({"where": "F", "tb": traceback.format_exc()})
        o["completed"] = False
    return o


# ------------------------------------------------------------------------------------------------ engine runs
def item_runs(name, outdir, dev):
    """items that are engine runs; each run is its own JSON (per-run exception capture is inside SE.E)."""
    jobs = {
        "A2": [("A2", dict(m=1, eta0=17, x_c=2, N0=200, route="B", method="Q", Bud="0.01", T=None))],
        "A3": [("A3", dict(m=1, eta0=17, x_c=2, N0=200, route="A", method="Q", Bud="0.01", T=None))],
        "A5a": [("A5a_Q", dict(m=16, eta0=17, x_c=2, N0=200, route="B", method="Q", Bud="0.04", T=None)),
                ("A5a_U", dict(m=16, eta0=17, x_c=2, N0=200, route="B", method="U", Bud="0.04", T=None))],
        "B1": [("B1_m10", dict(m=10, eta0=17, x_c=2, N0=200, route="A", method="Q", Bud=None, T=None)),
               ("B1_m9", dict(m=9, eta0=17, x_c=2, N0=200, route="A", method="Q", Bud=None, T=None)),
               ("B1_m7", dict(m=7, eta0=17, x_c=2, N0=200, route="A", method="Q", Bud="0.75", T=None))],
        "B2": [("B2_m320", dict(m=320, eta0=17, x_c=4, N0=20000, route="B", method="U", Bud=None, T=None))],
        "B5": [("B5_plant_dd2", dict(m=12, eta0=17, x_c=2, N0=200, route="B", method="U", Bud="0.04", T=None, plants={"dd2": True}))],
        "B6": [("B6_plant_theta0", dict(m=12, eta0=17, x_c=2, N0=200, route="B", method="U", Bud=None, T=None, plants={"theta0": True},
                                        cell_subset=[383]))],
        "B7": [("B7_plant_tail", dict(m=64, eta0=17, x_c=2, N0=200, route="B", method="U", Bud=None, T=None))],
        "AFTER": [("INFO_routeA_m8", dict(m=8, eta0=17, x_c=2, N0=200, route="A", method="Q", Bud=None, T=None))]
                 + [("INFO_B_m%d" % m, dict(m=m, eta0=17, x_c=4, N0=20000, route="B", method="U", Bud=None, T=None)) for m in range(300, 307)],
    }[name]
    done = []
    for fn, kw in jobs:
        guard = os.environ.get("SYMM_GUARD_FILE")
        if guard and os.path.exists(guard):
            print("GUARD file present (%s): stopping before %s" % (guard, fn), flush=True)
            break
        pl = dict(kw.pop("plants", {}))
        if name == "AFTER":
            pl["INFO_unscored"] = True
        t0 = time.time()
        try:
            r = run_E(kw.pop("m"), kw.pop("eta0"), kw.pop("x_c"), kw.pop("N0"), kw.pop("route"), kw.pop("method"), dev=dev, plants=pl,
                      label=fn, **kw)
        except Exception:
            r = header(fn, dev)
            r["exceptions"].append({"where": fn, "tb": traceback.format_exc()})
            r["completed"] = False
        r["item_file"] = fn
        SE.write_json(r, os.path.join(outdir, fn + ".json"))
        res = r.get("results", {})
        print("RUN %s done %.0fs completed=%s G1=%s D1=%s e_L=%s cval=%s" % (fn, time.time() - t0, r.get("completed"), res.get("G1_all_cells"),
              res.get("D1_all_cells"), res.get("e_L"), res.get("cval")), flush=True)
        done.append(fn)
    return done


def item_A5b(outdir, dev):
    o = header("A5b", dev)
    o["runs"] = {}
    for (m, xc, N0) in ((14, 2, 200), (15, 2, 200), (16, 2, 200), (33, 4, 20000)):
        try:
            r = SE.integral_rows(m, 17, xc, N0, (0, 192, 383), plants={"DEV": True} if dev else {})
            o["runs"][str(m)] = r
            o["exceptions"] += r.get("exceptions", [])
        except Exception:
            o["exceptions"].append({"where": "A5b m=%d" % m, "tb": traceback.format_exc()})
    o["completed"] = not o["exceptions"]
    return o


ORDER = ["A6", "A4", "F", "A1", "A2", "A3", "B3", "B4", "A5a", "A5b", "B1"]
SIMPLE = {"A1": item_A1, "A4": item_A4, "A6": item_A6, "B3": item_B3, "B4": item_B4, "F": item_F, "A5b": item_A5b}
RUNS = {"A2", "A3", "A5a", "B1", "B2", "B5", "B6", "B7", "AFTER"}


def do_item(name, outdir, dev):
    t0 = time.time()
    if name in SIMPLE:
        try:
            o = SIMPLE[name](outdir, dev)
        except Exception:
            o = header(name, dev)
            o["exceptions"].append({"where": name, "tb": traceback.format_exc()})
            o["completed"] = False
        o["seconds"] = round(time.time() - t0, 1)
        SE.write_json(o, os.path.join(outdir, name + ".json"))
        print("ITEM %s done %.0fs completed=%s" % (name, time.time() - t0, o.get("completed")), flush=True)
    elif name in RUNS:
        item_runs(name, outdir, dev)
    else:
        raise SystemExit("unknown item " + name)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="SYMM controls (CC-SPEC-SYMM-v3 A, B, F)")
    ap.add_argument("--item", type=str, default=None)
    ap.add_argument("--outdir", type=str, required=True)
    ap.add_argument("--dev", action="store_true")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    if a.item is None:
        raise SystemExit("--item required (A1 A2 A3 A4 A5a A5b A6 B1 B2 B3 B4 B5 B6 B7 F AFTER ALL)")
    items = ORDER if a.item == "ALL" else [a.item]
    for it in items:
        if it not in SIMPLE and it not in RUNS:
            raise SystemExit("unknown item " + it)
    os.makedirs(a.outdir, exist_ok=True)
    if a.dry:
        P, p1 = SE.P_only(1, 17)
        print("DRY OK symm_controls items=%s outdir=%s P(1,17)=%s" % (",".join(items), a.outdir, P.str(10)))
        raise SystemExit(0)
    for it in items:
        do_item(it, a.outdir, a.dev)
