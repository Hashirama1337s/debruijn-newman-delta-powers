# zero_tables.py -- ZERO-T2 staircase driver (build seat, 2026-12-17). Copies the structure of the sealed symm/cc/symm_tables.py
# (envelope run per (block, class), then per-degree arithmetic from closed forms) and replaces the fixed height 17 by the staircase
#   sigma1(m) := least multiple of 1/4 that is >= log2(m+1) + 1   (DESIGN-ZERO-v1 2.4), eta0(m) = 2 sigma1(m) - 1,
# and the fixed cut by the moving cut of zero_engine.tail_rule (DESIGN-ZERO-v1 1.3; LEMMA-ZERO-amend1.md).
#
# BLOCKS. A unit is (block, class). A block is a maximal run of consecutive m in [M_LO, M_max] on which sigma1(m) AND (x_c, N0) are
# constant; the class is odd / 0 mod 4 / 2 mod 4. Within a unit the height, the cut and N0 are constant, so the sealed envelope argument
# ([LS] section 7, rules E1-E6) applies verbatim: no monotonicity in sigma1 or in x_c is used anywhere (see LEMMA-ZERO-amend1.md A4).
# One envelope run at the largest member m_K of each unit gives (e_G, e_D, g_A, J, Jf) per cell; for each m of the unit the driver
# computes P_m, the K-checks, the domain guard and the closed forms of degree m at the unit's height and cut, e_R(m) from the envelope's
# per-cell balls, e_L(m) = UP(e_G^env) + UP(e_D^env) + e_R(m), L1: e_L(m) <= Bud, and c_m = pull(P_m, Bud, eta0) (spec 6.2).
# Speed (plan A of zero/t2_speed/SPEEDUP-ZERO.md, adopted by the lead): per-unit running sums of the per-factor Gamma terms
# (guarded: direct engine values at both ends of every unit must agree, ball containment both ways, else the unit is refused),
# K1 per degree (K2-K7 are envelope-level, LEMMA-ZERO-amend1 A4), envelope cell balls parsed once per unit.
#
#   --what LAYOUT       block layout + exact coverage check (no arithmetic)
#   --what UNITS        envelope + per-degree for the selected units (normal mode); --shard i/n picks a cost-balanced share
#   --what TABLE        combine every PD_*.json of --outdir into T2_table.json (coverage, per-m rows, rate)
#   --units b03:odd,b04:0mod4   select units by name (default: all units of the layout)
#   --mmax M            M_max (default 3000)
#   --plant P           planted variants (all recorded in every output JSON): dd2 (envelope coefficients d_2), crash_m=M (forced
#                       exception in the per-degree row of degree M), env_crash_cell=K (engine plant force_exception_cell=K)
#   --dev               labels outputs DEV and allows overwriting
# Per-item errors are caught and recorded: an exception in one degree never stops the unit; an exception in one unit never stops the next.
# No flint object is ever pickled: parallelism is two separate OS processes (--shard 0/2 and --shard 1/2), each writing its own files.
import sys, os, json, time, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import zero_engine as ZE  # noqa: E402
from flint import arb, acb, fmpq  # noqa: E402

M_LO = 281                      # first degree of T2 (the sealed SYMM table ends at 280)
BUD = "6"                       # block budget, every unit (BAR-ZERO-T2 "Points"); float e_L <= 4.1 at K_eff >= 1
CLASSES = ("odd", "0mod4", "2mod4")


# ------------------------------------------------------------------------------------------------ the staircase (exact integers)
def q_of(m):
    """sigma1(m) = q/4 with q the least integer such that q/4 >= log2(m+1) + 1, i.e. 2^(q-4) >= (m+1)^4."""
    return ((m + 1) ** 4 - 1).bit_length() + 4


def sigma1_of(m):
    return fmpq(q_of(m), 4)


def eta0_of(m):
    return 2 * sigma1_of(m) - 1          # = (q - 2)/2, denominator <= 2


def klass(m):
    return "odd" if m % 2 else ("0mod4" if m % 4 == 0 else "2mod4")


def T_of(m):
    """threshold T(m) = 2 log2(m)/m (a ball; scored as UP(cval) < LO(T))."""
    return 2 * arb(m).log() / (arb(2).log() * m)


def layout(mmax, mlo=M_LO):
    """list of blocks [(idx, m0, m1, q, (x_c, N0))] and units {name: dict}."""
    blocks = []
    m = mlo
    while m <= mmax:
        key = (q_of(m), ZE.tail_rule(m))
        m1 = m
        while m1 + 1 <= mmax and (q_of(m1 + 1), ZE.tail_rule(m1 + 1)) == key:
            m1 += 1
        blocks.append((len(blocks), m, m1, key[0], key[1]))
        m = m1 + 1
    units = {}
    for (i, m0, m1, q, tr) in blocks:
        for cl in CLASSES:
            mem = [x for x in range(m0, m1 + 1) if klass(x) == cl]
            if not mem:
                continue
            name = "b%02d:%s" % (i, cl)
            units[name] = {"name": name, "block": i, "m0": m0, "m1": m1, "q": q, "sigma1": str(fmpq(q, 4)), "eta0": str(fmpq(q - 2, 2)),
                           "x_c": tr[0], "N0": tr[1], "class": cl, "members": mem, "mK": max(mem)}
    return blocks, units


def coverage(mmax, units, mlo=M_LO):
    """E3 + E1 + E2' (exact): every m in [mlo, mmax] in exactly one unit, with m <= mK, same class, same height, same (x_c, N0);
    every unit has c = sigma1 - x_c >= 3 and h/2 < R = 30 (guard)."""
    seen = {}
    bad = []
    for u in units.values():
        for m in u["members"]:
            seen.setdefault(m, []).append(u["name"])
            if not (m <= u["mK"] and klass(m) == klass(u["mK"]) == u["class"]):
                bad.append((m, "class/mK"))
            if q_of(m) != u["q"] or ZE.tail_rule(m) != (u["x_c"], u["N0"]):
                bad.append((m, "height or cut differs inside unit"))
        s1 = fmpq(u["q"], 4)
        if not (s1 - u["x_c"] >= 3):
            bad.append((u["name"], "c < 3"))
        if not ((s1 + fmpq(1, 2)) / 2 < 30):
            bad.append((u["name"], "h/2 >= R"))
    for m in range(mlo, mmax + 1):
        if len(seen.get(m, [])) != 1:
            bad.append((m, "units=%r" % seen.get(m)))
    extra = [m for m in seen if not (mlo <= m <= mmax)]
    out = {"m_range": [mlo, mmax], "n_degrees": len(seen), "n_units": len(units), "bad": bad[:50], "n_bad": len(bad), "extra": extra}
    out["pass"] = (not bad and not extra and len(seen) == mmax - mlo + 1)
    return out


def shard_units(units, i, n):
    """greedy cost balance (cost ~ mK + 0.3 * sum of members / 1000, deterministic order)."""
    order = sorted(units.values(), key=lambda u: (-u["mK"], u["name"]))
    load = [0.0] * n
    pick = [[] for _ in range(n)]
    for u in order:
        j = min(range(n), key=lambda t: (load[t], t))
        load[j] += u["mK"] + 0.3 * len(u["members"]) * u["mK"] / 1000.0
        pick[j].append(u["name"])
    return pick[i]


# ------------------------------------------------------------------------------------------------ plants
def parse_plant(s):
    pl = {}
    if not s:
        return pl
    for tok in s.split(","):
        if tok == "dd2":
            pl["dd2"] = True
        elif tok.startswith("crash_m="):
            pl["crash_m"] = int(tok.split("=")[1])
        elif tok.startswith("env_crash_cell="):
            pl["force_exception_cell"] = int(tok.split("=")[1])
        else:
            raise SystemExit("unknown plant %r" % tok)
    return pl


# ------------------------------------------------------------------------------------------------ envelope + per-degree
def env_file(outdir, u):
    return os.path.join(outdir, "ENV_%s_m%05d.json" % (u["name"].replace(":", "_"), u["mK"]))


def pd_file(outdir, u):
    return os.path.join(outdir, "PD_%s.json" % u["name"].replace(":", "_"))


def run_env(u, outdir, plants, dev):
    pl = {k: v for k, v in plants.items() if k in ("dd2", "force_exception_cell")}
    if dev:
        pl["DEV"] = True
    t0 = time.time()
    try:
        r = ZE.E(u["mK"], fmpq(*[int(x) for x in u["eta0"].split("/")]) if "/" in u["eta0"] else fmpq(int(u["eta0"])), u["x_c"], u["N0"],
                 "B", "U", plants=pl, Bud=None, T=None, label="ZERO_T2_ENV_" + u["name"], progress=False)
    except Exception:
        r = {"label": "ZERO_T2_ENV_" + u["name"], "exceptions": [{"where": "driver", "tb": traceback.format_exc()}], "completed": False,
             "plants": pl, "status_ok": False, "status": "EXCEPTION driver"}
    r["unit"] = {k: v for k, v in u.items() if k != "members"}
    ZE.write_json(r, env_file(outdir, u))
    return r, time.time() - t0


def env_usable(env, u):
    why = []
    if env.get("status_ok") is not True:
        why.append("status_ok=%r (%s)" % (env.get("status_ok"), env.get("status")))
    inp = env.get("inputs") or {}
    want = {"m": u["mK"], "eta0": u["eta0"], "x_c": u["x_c"], "N0": u["N0"], "route": "B", "method": "U", "cell_subset": None,
            "kchecks_only": False}
    for k, v in want.items():
        if inp.get(k, "<absent>") != v:
            why.append("input %s=%r != %r" % (k, inp.get(k, "<absent>"), v))
    if not (env.get("K") or {}).get("all_pass"):
        why.append("K")
    if [c.get("k") for c in env.get("cells", [])] != list(range(384)) or not isinstance(env.get("blockS"), dict):
        why.append("cells")
    return why


class RunSums:
    """Plan A item 1 (SPEEDUP-ZERO S1): running sums of the per-factor Gamma terms inside ONE unit (fixed sigma1, x_c; one class).
    G_{m'} = G_m x (extra Gamma_C factors) ([LS] section 7), so each per-degree Gamma quantity is the previous one plus the new factors'
    terms. The terms are the engine's own (zero_engine.g / g1 / g2 summands, same arb/acb calls); only the order of addition differs,
    so every ball is an enclosure of the same real number. Kept: g at sigma1, 3/2, 3/2 + eta0, 7/2, xm (closed forms of [LS] 5);
    g1(sigma1) = P_m; g2(sigma1) = p1. The Gamma_R term (even m; nu constant in a class) is added per degree, never accumulated."""

    def __init__(self, u):
        self.sigma1 = fmpq(u["q"], 4)
        self.eta0 = 2 * self.sigma1 - 1
        self.x_c = u["x_c"]
        self.xm = max(fmpq(7, 2), fmpq(self.x_c))
        s1 = arb(self.sigma1)
        self.X = {"s1": s1, "32": arb(3) / 2, "32e": arb(3) / 2 + arb(self.eta0), "72": arb(7) / 2, "xm": arb(self.xm)}
        self.LOG2 = arb(2).log()
        self.pi = arb.pi()
        self.L2PI = (2 * self.pi).log()
        self.LPI = self.pi.log()
        self.Cg = {k: arb(0) for k in self.X}
        self.Cg1 = arb(0)
        self.Cg2 = arb(0)
        self.jnext = 1 if u["class"] == "odd" else 2
        self.nterms = 0

    def advance(self, m):
        while self.jnext <= m:
            mu = arb(fmpq(11 * self.jnext, 2))
            for k, x in self.X.items():
                self.Cg[k] += self.LOG2 - (x + mu) * self.L2PI + (x + mu).lgamma()
            self.Cg1 += (self.X["s1"] + mu).digamma() - self.L2PI
            self.Cg2 += acb(self.X["s1"] + mu).polygamma(1).real
            self.jnext += 2
            self.nterms += 1

    def values(self, m):
        """(g dict, g1(sigma1), g2(sigma1)) of degree m, Gamma_R term included for even m."""
        self.advance(m)
        g = dict(self.Cg)
        g1, g2 = self.Cg1, self.Cg2
        if m % 2 == 0:
            nuA = arb((m // 2) % 2)
            for k, x in self.X.items():
                y = (x + nuA) / 2
                g[k] = g[k] + (-y * self.LPI + y.lgamma())
            y = (self.X["s1"] + nuA) / 2
            g1 = g1 + (y.digamma() - self.LPI) / 2
            g2 = g2 + acb(y).polygamma(1).real / 4
        return g, g1, g2


def agree(a, b):
    """direct vs running ball. Both enclose the same real number, so they must intersect (disjoint balls prove a bug); in addition
    their midpoints must agree to 1e-60 relative and both must satisfy the radius rule. (Strict containment of each other's midpoint
    is NOT required: the direct g2 ball has radius ~1e-75 and a different summation order moves the midpoint by a few ulps; DEV
    m = 861, b08:odd, see BUILD-NOTES-T2.md.)"""
    if not (a.overlaps(b) and ZE.radius_ok(a) and ZE.radius_ok(b)):
        return False
    scale = arb(1).max(abs(arb(a.mid())))
    return bool(abs(arb(a.mid()) - arb(b.mid())).upper() <= (arb("1e-60") * scale).lower())


def direct_check(m, rs):
    """Plan A guard: the engine's own direct setup() at degree m against the running sums. Returns (pass, detail)."""
    xc, N0 = ZE.tail_rule(m)
    st = ZE.setup(m, rs.eta0, xc, N0, "B", "U")
    g, g1, g2 = rs.values(m)
    pairs = {"g(s1)": (st.G0, g["s1"]), "P=g1(s1)": (st.P, g1), "p1=g2(s1)": (st.p1, g2)}
    for k, x in (("32", arb(3) / 2), ("32e", arb(3) / 2 + arb(rs.eta0)), ("72", arb(7) / 2), ("xm", arb(rs.xm))):
        pairs["g(%s)" % k] = (ZE.g(st, x), g[k])
    det = {k: agree(a, b) for k, (a, b) in pairs.items()}
    return all(det.values()), det


class CellData:
    """Plan A item 2 (SPEEDUP-ZERO S2): the envelope's per-cell balls parsed once per unit."""

    def __init__(self, env):
        self.rows = []
        for c in env["cells"] + [dict(env["blockS"], k="S", tl=None, th=None)]:
            if c.get("k") == "S":
                tl = th = arb(1) / 128
                twot = arb(256)
            else:
                tl, th = arb(c["tl"]), arb(c["th"])
                twot = 2 / tl
            self.rows.append((tl, th, twot, arb(c["EG"]), arb(c["ED"]), arb(c["gA"]), arb(c["JH0"]), arb(c["JH1"]), arb(c["JF0"]), arb(c["JF1"])))
        self.eG = ZE.UP(arb(env["results"]["e_G"]))
        self.eD = ZE.UP(arb(env["results"]["e_D"]))


def per_degree(m, rs, cd, env, u, Bud, plants):
    """sealed symm_tables.per_degree at the unit's height and cut, with Gamma sums from the unit's running sums (plan A).
    Per degree: K1 (all six items), domain guard, F.2, F.5, c >= 3, R0, L1, L2, L3, radius rule. K2-K7 are envelope-level (LEMMA-ZERO-amend1 A4)."""
    if plants.get("crash_m") == m:
        raise ZE.EngineError("forced exception (plant crash_m=%d)" % m)
    eta0 = eta0_of(m)
    xc, N0 = ZE.tail_rule(m)
    r = {"m": m, "class": klass(m), "eta0": str(eta0), "x_c": xc, "N0": N0, "env_mK": env["inputs"]["m"], "unit": u["name"]}
    if str(eta0) != u["eta0"] or (xc, N0) != (u["x_c"], u["N0"]) or klass(m) != u["class"] or m > u["mK"] or eta0 != rs.eta0:
        r["error"] = "degree not in unit"
        r["status_ok"] = False
        return r
    g, P, p1 = rs.values(m)
    st = ZE.St()                                   # the fields closed forms, E_terms and the guard read; values from the running sums
    st.m, st.d, st.eta0, st.x_c, st.N0 = m, m + 1, eta0, xc, N0
    st.sigma1 = rs.sigma1
    st.c = st.sigma1 - xc
    st.h = st.sigma1 + fmpq(1, 2)
    st.xm = rs.xm
    st.R, st.L = fmpq(30), fmpq(40)
    st.t0 = st.c + st.L
    st.pi = rs.pi
    st.theta_m = st.d * st.pi / 4
    st.P, st.p1, st.UPp1 = P, p1, ZE.UP(p1)
    st.G0 = g["s1"]
    st.cA = arb(st.c)
    gd = ZE.domain_guard(st)
    k1 = {"LO(P)>0": bool(P.lower() > 0), "UP(p1)<2": bool(p1.upper() < 2), "sigma1>=xm+1": bool(st.sigma1 >= st.xm + 1),
          "LO((sigma1-xm)P)>=1": bool((arb(st.sigma1 - st.xm) * P).lower() >= 1), "c>=1": bool(st.c >= 1), "eta0^2>=5": bool(eta0 ** 2 >= 5)}
    # closed forms of [LS] 5 (zero_engine.closed_forms, same formulas, g values from the running sums)
    cf = {}
    Zd = (arb(3) / 2).zeta() ** st.d
    g32 = g["32"]
    cf["Z_d"] = Zd
    cf["Rrefl"] = (g32 - g["32e"]).exp()
    cf["g31"] = arb(1).max((g32 - st.G0).exp())
    cf["gam2"] = (g["72"] - g32).exp()
    cf["kaps"] = Zd * arb(1).max(1 / cf["gam2"]) * (g32.max(g["xm"]) - st.G0).exp()
    hA = arb(st.h)
    cf["P2"] = P.max(2 * hA * (1 - st.UPp1 / 4))
    cf["h"] = hA
    cf["one_m_p14"] = 1 - st.UPp1 / 4
    r.update(sigma1=str(st.sigma1), c=str(st.c), P=ZE.S(P), p1=ZE.S(p1), K1=all(k1.values()), K1_items=k1, guard=gd["pass"], theta_m=ZE.S(st.theta_m))
    rem0 = arb(0)
    for (tl, th, twot, EG, ED, gA, JH0, JH1, JF0, JF1) in cd.rows:
        Th, Ea1, Ea2, Eb, ER = ZE.E_terms(st, cf, tl, th, twot, EG, ED, gA, JH0, JH1, JF0, JF1)
        rem0 = rem0.max(ZE.UP(ER))
    r["rem0"] = ZE.S(rem0)
    r["R0"] = bool(rem0.upper() <= arb("1e-9"))
    eR = rem0 / (1 - rem0)
    eL = cd.eG + cd.eD + eR
    r["e_R"] = ZE.S(eR)
    r["e_L"] = ZE.S(eL)
    B = arb(Bud)
    r["Bud"] = Bud
    r["L1"] = bool(eL.upper() <= B.lower())
    G0, cval = ZE.pull(P, B, eta0)
    r["G0"] = ZE.S(G0)
    r["L2"] = bool(G0.lower() > 0)
    r["cval"] = ZE.S(cval)
    T = T_of(m)
    r["T"] = ZE.S(T)
    r["L3"] = bool(cval is not None and cval.upper() < T.lower())
    r["rate"] = None if cval is None else ZE.S(cval * m * arb(2).log() / arb(m).log())       # c_m m / log2 m
    f2 = 2 * hA * (1 - st.UPp1 / 4) - 1 / hA
    r["F2"] = bool(f2.lower() >= 0)
    r["F5"] = bool(eta0 >= st.h)
    r["c>=3"] = bool(st.c >= 3)
    r["radius_ok"] = all(ZE.radius_ok(x) for x in (P, eL)) and (cval is None or ZE.radius_ok(cval))
    ok = (r["K1"] and r["guard"] and r["R0"] and r["L1"] and r["L2"] and r["L3"] and r["F2"] and r["F5"] and r["c>=3"] and r["radius_ok"])
    r["status_ok"] = bool(ok)
    return r


def run_unit(u, outdir, plants, dev, log):
    comb, per = ZE.instrument_sha()
    t0 = time.time()
    env, tenv = run_env(u, outdir, plants, dev)
    log("UNIT %s ENV m_K=%d eta0=%s x_c=%d done %.0fs status_ok=%s S0max=%s e_D=%s (%s)" % (
        u["name"], u["mK"], u["eta0"], u["x_c"], tenv, env.get("status_ok"), (env.get("results") or {}).get("S0max", "-")[:22],
        (env.get("results") or {}).get("e_D", "-")[:22], env.get("status")))
    o = {"item": "PD_" + u["name"], "unit": {k: v for k, v in u.items() if k != "members"}, "members": u["members"],
         "plants": dict(plants) | ({"DEV": True} if dev else {}), "instrument_sha256": comb, "instrument_files_sha256": per,
         "versions": ZE.versions(), "exceptions": [], "degrees": {}, "env_file": os.path.basename(env_file(outdir, u)),
         "env_status_ok": env.get("status_ok"), "env_seconds": round(tenv, 1), "rs_guard": {"pass": False}}
    t1 = time.time()
    why = env_usable(env, u)
    if why:
        o["exceptions"].append({"where": "envelope", "tb": "envelope run not usable: " + "; ".join(why)})
    else:
        try:
            rs = RunSums(u)
            cd = CellData(env)
            # GUARD (plan A): direct engine values at both ends of the unit must agree with the running sums, else the unit is refused
            ends = sorted(set([u["members"][0], u["members"][-1]]))
            rg = {"ends": ends, "detail": {}}
            rs_first = RunSums(u)
            ok0, det0 = direct_check(ends[0], rs_first)
            rg["detail"][str(ends[0])] = det0
            okN = True
            if len(ends) == 2:
                rs_last = RunSums(u)
                okN, detN = direct_check(ends[1], rs_last)
                rg["detail"][str(ends[1])] = detN
            rg["pass"] = bool(ok0 and okN)
            o["rs_guard"] = rg
            if not rg["pass"]:
                o["exceptions"].append({"where": "rs_guard", "tb": "running sums disagree with the direct engine values: %r" % rg["detail"]})
            else:
                for m in u["members"]:
                    try:
                        o["degrees"][str(m)] = per_degree(m, rs, cd, env, u, BUD, plants)
                    except Exception:
                        tb = traceback.format_exc()
                        o["degrees"][str(m)] = {"m": m, "exception": tb, "status_ok": False}
                        o["exceptions"].append({"where": "m=%d" % m, "tb": tb})
        except Exception:
            o["exceptions"].append({"where": "unit setup", "tb": traceback.format_exc()})
    o["pd_seconds"] = round(time.time() - t1, 1)
    o["seconds"] = round(time.time() - t0, 1)
    o["completed"] = not o["exceptions"]
    o["n_ok"] = sum(1 for v in o["degrees"].values() if v.get("status_ok") is True)
    o["unit_status_ok"] = bool(o["completed"] and env.get("status_ok") is True and o["rs_guard"].get("pass") is True
                               and o["n_ok"] == len(u["members"]))
    ZE.write_json(o, pd_file(outdir, u))
    log("UNIT %s PD n=%d ok=%d exceptions=%d rs_guard=%s pd %.1fs total %.0fs unit_status_ok=%s" % (
        u["name"], len(u["members"]), o["n_ok"], len(o["exceptions"]), o["rs_guard"].get("pass"), o["pd_seconds"], o["seconds"],
        o["unit_status_ok"]))
    return o


def table(outdir, mmax):
    blocks, units = layout(mmax)
    cv = coverage(mmax, units)
    comb, per = ZE.instrument_sha()
    o = {"item": "T2_table", "mmax": mmax, "Bud": BUD, "coverage": cv, "instrument_sha256": comb, "instrument_files_sha256": per,
         "rows": {}, "units": {}, "missing_units": [], "exceptions": []}
    rmax = None
    for name, u in units.items():
        p = pd_file(outdir, u)
        if not os.path.exists(p):
            o["missing_units"].append(name)
            continue
        try:
            d = json.load(open(p))
        except Exception:
            o["exceptions"].append({"where": name, "tb": traceback.format_exc()})
            continue
        o["units"][name] = {"unit_status_ok": d.get("unit_status_ok"), "n_ok": d.get("n_ok"), "plants": d.get("plants"),
                            "env_file": d.get("env_file"), "instrument_sha256": d.get("instrument_sha256"), "seconds": d.get("seconds")}
        for k, v in d.get("degrees", {}).items():
            o["rows"][k] = {kk: v.get(kk) for kk in ("m", "eta0", "x_c", "cval", "T", "rate", "e_L", "L1", "L3", "status_ok", "unit")}
            if v.get("rate"):
                x = arb(v["rate"])
                rmax = x if rmax is None else rmax.max(x)
    o["rate_max"] = None if rmax is None else ZE.S(rmax)
    o["n_rows"] = len(o["rows"])
    o["all_ok"] = bool(cv["pass"] and not o["missing_units"] and not o["exceptions"]
                       and all(r.get("status_ok") is True for r in o["rows"].values()) and len(o["rows"]) == mmax - M_LO + 1)
    ZE.write_json(o, os.path.join(outdir, "T2_table.json"))
    print("TABLE rows=%d missing_units=%d all_ok=%s rate_max=%s" % (o["n_rows"], len(o["missing_units"]), o["all_ok"], o["rate_max"]))
    return o


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="ZERO-T2 staircase driver")
    ap.add_argument("--what", required=True, choices=["LAYOUT", "UNITS", "TABLE"])
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--mmax", type=int, default=3000)
    ap.add_argument("--units", default=None)
    ap.add_argument("--shard", default=None, help="i/n")
    ap.add_argument("--plant", default=None)
    ap.add_argument("--dev", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    blocks, units = layout(a.mmax)
    logp = os.path.join(a.outdir, "progress%s.log" % ("" if not a.shard else "_shard" + a.shard.replace("/", "of")))

    def log(s):
        line = "%s %s" % (time.strftime("%H:%M:%S"), s)
        print(line, flush=True)
        with open(logp, "a") as f:
            f.write(line + "\n")

    if a.what == "LAYOUT":
        cv = coverage(a.mmax, units)
        for (i, m0, m1, q, tr) in blocks:
            print("block b%02d m=%d..%d sigma1=%s eta0=%s (x_c,N0)=%s mK: %s" % (
                i, m0, m1, fmpq(q, 4), fmpq(q - 2, 2), tr, ", ".join("%s=%d" % (u["class"], u["mK"]) for u in units.values() if u["block"] == i)))
        print("COVERAGE", json.dumps(cv))
        raise SystemExit(0 if cv["pass"] else 1)
    if a.what == "TABLE":
        table(a.outdir, a.mmax)
        raise SystemExit(0)
    plants = parse_plant(a.plant)
    cv = coverage(a.mmax, units)
    if not cv["pass"]:
        log("COVERAGE FAIL %r: refusing to run" % cv)
        raise SystemExit(3)
    names = list(units) if not a.units else a.units.split(",")
    if a.shard:
        i, n = [int(x) for x in a.shard.split("/")]
        names = [x for x in shard_units(units, i, n) if x in names]
    log("BEGIN UNITS n=%d mmax=%d plants=%r dev=%s shard=%s: %s" % (len(names), a.mmax, plants, a.dev, a.shard, ",".join(names)))
    tstart = time.time()
    for j, nm in enumerate(names):
        u = units.get(nm)
        if u is None:
            log("UNIT %s unknown: skipped (recorded)" % nm)
            continue
        if not a.dev and (os.path.exists(env_file(a.outdir, u)) or os.path.exists(pd_file(a.outdir, u))):
            log("UNIT %s output exists: refusing to overwrite (move it away first)" % nm)
            continue
        if os.path.exists(os.path.join(a.outdir, "STOP")):
            log("STOP file present: stopping before %s" % nm)
            break
        try:
            run_unit(u, a.outdir, plants, a.dev, log)
        except Exception:
            log("UNIT %s DRIVER EXCEPTION (recorded, next unit runs): %s" % (nm, traceback.format_exc().splitlines()[-1]))
        el = time.time() - tstart
        log("PROGRESS %d/%d units, elapsed %.0fs" % (j + 1, len(names), el))
    log("END UNITS elapsed %.0fs" % (time.time() - tstart))
