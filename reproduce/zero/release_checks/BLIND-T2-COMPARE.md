# Release gate: independent recomputation vs certified T2 (lead, 2026-12-17)
The gate named in BAR-ZERO-T2: float S0max and e_D at b08:odd and b26:odd, from [LS] + amend1 only, must agree within 1%.
Seat report: seatB_t2/REPORT.md. Certified values: t2/runs/t2/units/ENV_b08_odd_m01023.json and ENV_b26_odd_m19999.json.

| m | qty | certified (upper sums) | independent (exact quadrature) | rel. diff | certified >= independent |
|---|---|---|---|---|---|
| 1023 | P | 2975.747837191802414997522383 | 2975.74783719180241499752238318 | 0 (30 digits) | equal |
| 1023 | p1 | 0.56788717259183017753354 | 0.567887172591830177533540848 | 0 (30 digits) | equal |
| 1023 | S0max | 0.76687749645 | 0.76680616446 | 9.3e-5 | yes |
| 1023 | e_D | 3.71880400373 | 3.71541339874 | 9.1e-4 | yes |
| 1023 | e_G | 0.00168492827 | 0.00160170867 | 5.2% (U vs exact; same size as the SYMM seat B U/TM gap) | yes |
| 19999 | P | 87717.11608659084064726476 | 87717.1160865908406472647600865 | 0 (30 digits) | equal |
| 19999 | p1 | 0.80722292456099952721823 | 0.807222924560999527218229956 | 0 (30 digits) | equal |
| 19999 | S0max | 0.62641952320 | 0.62636947985 | 8.0e-5 | yes |
| 19999 | e_D | 1.93736485498 | 1.93607004950 | 6.7e-4 | yes |
| 19999 | e_G | 0.00150054758 | 0.00142666950 | 5.2% | yes |

GATE: PASS. S0max and e_D agree within 0.1% (gate: 1%). P and p1 agree to 30 digits. Every certified upper-sum value sits at or above the exact-quadrature value, as it must.
Disclosure: the seat saw p1 values and the c-range printed in amend1 and was not blind to those. It saw no P, e_G, e_D, S0max, e_L or c at the targets.
