# symm_theta.py -- SYMM build seat. Control A.0 of CC-SPEC-SYMM-v3.md (theta symmetry; FLOAT, mpmath 30 digits). Own code; the gate's
# scripts are not imported. The Gamma shifts come from symm_engine.gamma_data (the same function the engine uses, section 1.1).
#
# Truncation NT = 1600 for every m and every null. Underflow rule (A.0): if mpmath.meijerg raises at term n and |W((n-1) y)| < 1e-300,
# that term and all later terms on that side count as 0 and the stop index is printed; otherwise INSTRUMENT FAIL. No other early stop.
# R(y) := theta(1/y)/(y theta(y)), y in {1.1, 1.3, 1.7}; printed at truncation 800 (information) and 1600 (scored).
# Cases: m = 1..8 (positive; |R - eps_m| <= 5e-3) and nulls N1 (m=2, nu=0), N2 (m=4, nu=1), N3 (m=6, nu=0), N4 (m=3, mu_1 = 6), each must FAIL
# the symmetry: max_y |R - 1| > 0.05 and max_y |R + 1| > 0.05. Every case runs under its own exception capture (L.2).
import sys, os, json, time, traceback
import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import symm_engine as SE  # noqa: E402

mp.mp.dps = 30
NT = 1600
CUT_INFO = 800
YS = ("1.1", "1.3", "1.7")
NULLS = {"N1": (2, {"nu_force": 0}), "N2": (4, {"nu_force": 1}), "N3": (6, {"nu_force": 0}), "N4": (3, {"mu6": True})}


def eps_m(m):
    return -1 if m % 8 in (3, 5) else 1


def tau_table(N):
    """tau(n), 1 <= n <= N, exact: q prod (1 - q^n)^24, with prod (1 - q^n) = sum_k (-1)^k q^{k(3k-1)/2} (Euler)."""
    P = [0] * (N + 1)
    P[0] = 1
    k = 1
    while k * (3 * k - 1) // 2 <= N:
        sg = -1 if k % 2 else 1
        P[k * (3 * k - 1) // 2] += sg
        if k * (3 * k + 1) // 2 <= N:
            P[k * (3 * k + 1) // 2] += sg
        k += 1

    def mul(Aa, Bb):
        C = [0] * (N + 1)
        nzA = [(i, a) for i, a in enumerate(Aa) if a]
        for i, a in nzA:
            lim = N - i
            for j in range(lim + 1):
                b = Bb[j]
                if b:
                    C[i + j] += a * b
        return C
    P2 = mul(P, P)
    P4 = mul(P2, P2)
    P8 = mul(P4, P4)
    P16 = mul(P8, P8)
    P24 = mul(P16, P8)
    tau = [0] * (N + 1)
    for n in range(1, N + 1):
        tau[n] = P24[n - 1]
    return tau


def primes_upto(N):
    s = [True] * (N + 1)
    s[0] = s[1] = False
    i = 2
    while i * i <= N:
        if s[i]:
            for j in range(i * i, N + 1, i):
                s[j] = False
        i += 1
    return [i for i in range(N + 1) if s[i]]


def coeffs(m, N, tau):
    loc = {}
    for p in primes_upto(N):
        th = mp.acos(mp.mpf(tau[p]) / (2 * mp.power(p, mp.mpf(11) / 2)))
        K = 1
        while p ** (K + 1) <= N:
            K += 1
        h = [mp.mpc(1)] + [mp.mpc(0)] * K
        for i in range(m + 1):
            r = mp.expj((m - 2 * i) * th)
            for kk in range(1, K + 1):
                h[kk] += r * h[kk - 1]
        loc[p] = [mp.re(x) for x in h]
    a = [mp.mpf(0)] * (N + 1)
    a[1] = mp.mpf(1)
    for n in range(2, N + 1):
        x, v = n, mp.mpf(1)
        p = 2
        while p * p <= x:
            if x % p == 0:
                e = 0
                while x % p == 0:
                    x //= p
                    e += 1
                v *= loc[p][e]
            p += 1
        if x > 1:
            v *= loc[x][1]
        a[n] = v
    return a


def shifts(m, plants):
    mus, nR, nu = SE.gamma_data(m, plants)
    M = []
    for mu in mus:
        v = mp.mpf(int(mu.p)) / int(mu.q)
        M += [v, v + 1]
    if nR:
        M.append(mp.mpf(nu))
    return M


class UnderflowFail(Exception):
    pass


def theta_side(a, M, y, cuts):
    """sum_{n=1}^{NT} a_n W(n y) with the underflow rule; returns ({cut: partial sum}, stop index or None)."""
    d = len(M)
    bb = [x / 2 for x in M]
    pid = mp.pi ** d
    s = mp.mpf(0)
    res = {}
    stop = None
    prevW = None
    for n in range(1, NT + 1):
        if stop is None:
            try:
                w = mp.meijerg([[], []], [bb, []], pid * (n * y) ** 2)
            except Exception as ex:
                if prevW is not None and abs(prevW) < mp.mpf("1e-300"):
                    stop = n
                    w = mp.mpf(0)
                else:
                    raise UnderflowFail("meijerg raised at n=%d with |W((n-1)y)| = %s: %r" % (n, mp.nstr(prevW, 5) if prevW is not None else "n/a", ex))
            else:
                prevW = w
            s += a[n] * w
        if n in cuts:
            res[n] = s
    return res, stop


def run_case(name, m, plants, a_cache, tau):
    t0 = time.time()
    out = {"case": name, "m": m, "plants": plants, "NT": NT, "kind": "null" if name.startswith("N") else "positive"}
    M = shifts(m, plants)
    out["M"] = [mp.nstr(x, 6) for x in M]
    out["eps_m"] = eps_m(m)
    if m not in a_cache:
        a_cache[m] = coeffs(m, NT, tau)
    a = a_cache[m]
    per = {}
    for ys in YS:
        ty = time.time()
        y = mp.mpf(ys)
        A_, sA = theta_side(a, M, 1 / y, (CUT_INFO, NT))
        B_, sB = theta_side(a, M, y, (CUT_INFO, NT))
        R8 = A_[CUT_INFO] / (y * B_[CUT_INFO])
        R16 = A_[NT] / (y * B_[NT])
        per[ys] = {"R800_INFO": mp.nstr(R8, 15), "R1600": mp.nstr(R16, 15), "theta_inv_y": mp.nstr(A_[NT], 15), "theta_y": mp.nstr(B_[NT], 15),
                   "stop_inv_y": sA if sA is not None else "none", "stop_y": sB if sB is not None else "none",
                   "seconds": round(time.time() - ty, 1)}
        print("  A.0 %s m=%d y=%s R800=%s R1600=%s stops=(%s,%s) %.0fs" % (name, m, ys, mp.nstr(R8, 10), mp.nstr(R16, 10),
              per[ys]["stop_inv_y"], per[ys]["stop_y"], time.time() - ty), flush=True)
    out["per_y"] = per
    Rs = [mp.mpf(per[ys]["R1600"]) for ys in YS]
    if out["kind"] == "positive":
        dev = max(abs(R - eps_m(m)) for R in Rs)
        out["max_abs_R_minus_eps"] = mp.nstr(dev, 6)
        out["pass"] = bool(dev <= mp.mpf("5e-3"))
    else:
        d1 = max(abs(R - 1) for R in Rs)
        d2 = max(abs(R + 1) for R in Rs)
        out["max_abs_R_minus_1"] = mp.nstr(d1, 6)
        out["max_abs_R_plus_1"] = mp.nstr(d2, 6)
        out["fails_symmetry"] = bool(d1 > mp.mpf("0.05") and d2 > mp.mpf("0.05"))
        out["pass"] = out["fails_symmetry"]       # a null "passes" as a control when it fails the symmetry
    out["seconds"] = round(time.time() - t0, 1)
    return out


def main(case_names, outpath, dev):
    t0 = time.time()
    comb, per = SE.instrument_sha()
    res = {"control": "A.0", "label": "DEV" if dev else None, "plants": {"DEV": True} if dev else {}, "instrument_sha256": comb,
           "instrument_files_sha256": per, "versions": SE.versions(), "NT": NT, "cases": {}, "exceptions": []}
    tau = tau_table(NT + 1)
    checks = {1: 1, 2: -24, 3: 252, 6: -6048, 11: 534612}
    res["tau_asserts"] = {str(k): (tau[k] == v) for k, v in checks.items()}
    if not all(res["tau_asserts"].values()):
        res["instrument_fail"] = "tau asserts"
        SE.write_json(res, outpath)
        return res
    res["tau_seconds"] = round(time.time() - t0, 1)
    a_cache = {}
    for name in case_names:
        if name in NULLS:
            m, pl = NULLS[name]
        else:
            m, pl = int(name), {}
        try:
            res["cases"][name] = run_case(name, m, pl, a_cache, tau)
        except Exception:
            tb = traceback.format_exc()
            res["cases"][name] = {"case": name, "m": m, "plants": pl, "exception": tb, "pass": None, "VOID": True}
            res["exceptions"].append({"where": name, "tb": tb})
        SE.write_json(res, outpath)
    pos = [res["cases"][k] for k in res["cases"] if not k.startswith("N")]
    nul = [res["cases"][k] for k in res["cases"] if k.startswith("N")]
    res["positive_all_pass"] = all(c.get("pass") is True for c in pos) if pos else None
    res["nulls_all_fail_symmetry"] = all(c.get("pass") is True for c in nul) if nul else None
    res["seconds"] = round(time.time() - t0, 1)
    SE.write_json(res, outpath)
    return res


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="A.0 theta-symmetry control (CC-SPEC-SYMM-v3)")
    ap.add_argument("--cases", type=str, default="1,2,3,4,5,6,7,8,N1,N2,N3,N4")
    ap.add_argument("--out", type=str, required=True)
    ap.add_argument("--dev", action="store_true")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    if a.dry:
        names = [x.strip() for x in a.cases.split(",") if x.strip()]
        for nm in names:
            if nm in NULLS:
                shifts(*NULLS[nm])
            else:
                shifts(int(nm), {})
        print("DRY OK symm_theta cases=%s out=%s" % (",".join(names), a.out))
        raise SystemExit(0)
    r = main([x.strip() for x in a.cases.split(",") if x.strip()], a.out, a.dev)
    print(json.dumps({"positive_all_pass": r.get("positive_all_pass"), "nulls_all_fail_symmetry": r.get("nulls_all_fail_symmetry"),
                      "seconds": r.get("seconds"), "exceptions": len(r.get("exceptions", []))}, indent=1))
