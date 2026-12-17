# n4_plant_t1.py -- BAR-ZERO-T1 item N4 (planted error, instrument sensitivity). Build seat, 2026-12-17.
# The engine CLI has no plant switch, so this wrapper imports the SEALED engine from symm/cc (unchanged, no bytecode written there)
# and calls its own E(...) with the sealed plant flag {"dd2": True} (spec B.5: coefficients d_2(n) in place of d_{m+1}(n)), at the
# Z1 point m = 320, eta0 = 19, Bud = 1, tail rule of the engine. The engine records the plant in the JSON and hashes its own files.
# --dry: resolve everything (paths, arguments, tail rule) and stop before E() is called (no computation, no output file).
import sys, os, json

sys.dont_write_bytecode = True
ENGINE_DIR = "<LAB>/symm/cc"
M, ETA0, BUD = 320, (19, 1), "1"
PLANTS = {"dd2": True}


def main():
    import argparse
    ap = argparse.ArgumentParser(description="BAR-ZERO-T1 N4 planted run")
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", default="ZERO_T1_N4")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    sys.path.insert(0, ENGINE_DIR)
    import symm_engine as SE
    from flint import fmpq
    xc, N0 = SE.tail_rule(M)
    eta0 = fmpq(*ETA0)
    if a.dry:
        print("PARSECHECK N4 would call E(m=%d, eta0=%s, x_c=%d, N0=%d, route='B', method='U', plants=%r, Bud=%r, T=None, label=%r) -> %s"
              % (M, eta0, xc, N0, PLANTS, BUD, a.label, a.out), flush=True)
        return 0
    o = SE.E(M, eta0, xc, N0, "B", "U", plants=dict(PLANTS), Bud=BUD, T=None, label=a.label)
    SE.write_json(o, a.out)
    r = o.get("results", {})
    print(json.dumps({"completed": o.get("completed"), "plants": o.get("plants"), "K_all": o.get("K", {}).get("all_pass"),
                      "D1": r.get("D1_all_cells"), "S0max": r.get("S0max"), "e_D": r.get("e_D"), "seconds": o.get("seconds")}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
