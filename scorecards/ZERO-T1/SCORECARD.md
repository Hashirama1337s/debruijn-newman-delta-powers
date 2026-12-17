# Scorecard

| Test | Verdict | Measured | Sealed |
|---|---|---|---|
| ZERO-T1: bar-zero-t1.md, verdict_zero_t1.py<br>⚠ disclosed slip: verdict NULL line prints theory-free null c values (quad/pow) that disagree with the BAR's 0.0451-0. | 🟢 HOLD<br>🟢 C0 🟢 N1 🟢 Z1 🟢 Z2 🟢 Z3 🟢 Z4 🟢 N2 🟢 N3 🟢 N4 🟢 F 🟢 S1 🟢 H 🟢 S4 🟢 NULL | m=320 certified at eta0=19 (c<0.04695), 35/2 (c<0.04451), 513/20 (c<0.05824); m= | 2026-12-17 `91bf8e4867` |

1 HOLD · 0 FAILED · 0 VOID · 0 open. Every row was sealed (hashed) before its run; FAILED rows are results, not deletions. Verify: `python lab.py verify`.
