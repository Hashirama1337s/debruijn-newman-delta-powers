# parsecheck_t1.py -- BAR-ZERO-T1 parse-check of a sealed-engine command line (sealed-test rule 10). No computation, no output file.
# Usage: parsecheck_t1.py <path to symm_engine.py> <exactly the engine arguments run_zero_t1.sh will pass>
# It executes the UNCHANGED engine file as __main__ (runpy) with those arguments: argparse, the tail rule, the fmpq parse of
# --eta0 and the cell list all run for real. A trace hook stops the process at the first line of the engine function E(...),
# i.e. before instrument hashing, setup or any arithmetic, prints the arguments E received, and exits 0.
# Exit codes: 0 = reached E with these arguments; 2 = argparse refused; 4 = E never reached; other = an exception before E.
import sys, os, runpy

sys.dont_write_bytecode = True


def main():
    if len(sys.argv) < 2:
        print("usage: parsecheck_t1.py ENGINE ARGS...")
        sys.exit(2)
    engine = os.path.abspath(sys.argv[1])
    sys.argv = [engine] + sys.argv[2:]

    def tracer(frame, event, arg):
        if event == "call" and frame.f_code.co_name == "E" and os.path.abspath(frame.f_code.co_filename) == engine:
            loc = frame.f_locals
            keys = ["m", "eta0", "x_c", "N0", "route", "method", "plants", "Bud", "T", "cell_subset", "kchecks_only", "label"]
            print("PARSECHECK reached E(): " + ", ".join("%s=%r" % (k, str(loc.get(k)) if k == "eta0" else loc.get(k)) for k in keys), flush=True)
            sys.stdout.flush()
            os._exit(0)
        return None

    sys.settrace(tracer)
    runpy.run_path(engine, run_name="__main__")
    sys.settrace(None)
    print("PARSECHECK: E() was never reached")
    sys.exit(4)


if __name__ == "__main__":
    main()
