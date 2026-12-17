# Heat-dial bounds for the powers of Delta: three sealed tests

| Test | Verdict | Measured | Sealed |
|---|---|---|---|
| SYMM: bar-symm.md, cc-spec-symm-sealed.md, lemma-symm-sealed.md, verdict_symm.py<br>⚠ instrument: STALE: verdict_symm.json names instrument hash(es) 07720b67f8e2a47a808e... but none is a pinned inst | 🟢 HOLD<br>🟢 A 🟢 B 🟢 T1 🟢 T2 🟢 T3 🟢 A2b | All sealed items PASS: instrument A.0-A.6 PASS (m=1 c 0.4920076682 reproduced, A | 2026-12-17 `d3c2583aa5` |
| ZERO-T1: bar-zero-t1.md, verdict_zero_t1.py<br>⚠ disclosed slip: verdict NULL line prints theory-free null c values (quad/pow) that disagree with the BAR's 0.0451-0. | 🟢 HOLD<br>🟢 C0 🟢 N1 🟢 Z1 🟢 Z2 🟢 Z3 🟢 Z4 🟢 N2 🟢 N3 🟢 N4 🟢 F 🟢 S1 🟢 H 🟢 S4 🟢 NULL | m=320 certified at eta0=19 (c<0.04695), 35/2 (c<0.04451), 513/20 (c<0.05824); m= | 2026-12-17 `91bf8e4867` |
| ZERO-T2: bar-zero-t2.md, verdict_zero_t2.py | 🟢 HOLD<br>🟢 Z1R 🟢 C0R 🟢 N1 🟢 NCUT 🟢 GRD 🟢 ENV 🟢 N4 🟢 OFFEND 🟢 PTS 🟢 COV 🟢 RATE 🟢 KLAW 🟢 NULL | every m in 281..20000 (19720 degrees) certified c_m < 2 log2(m)/m; max c_m m/log | 2026-12-17 `d4cbbd0c54` |

3 HOLD · 0 FAILED · 0 VOID · 0 open. Every row was sealed (hashed) before its run; FAILED rows are results, not deletions. Verify: `python lab.py verify`.
