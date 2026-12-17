# Figure captions and sources

Both figures are drawn by `figures/make_figures.py` from shipped files only; no number is typed into a plot. Each
plotted bound is the printed upper value of `data/delta_powers_c.csv`, which `tools/build_data.py` asserts to lie above
its certified ball (balls about 1e-40 wide, far below one pixel).

## dial_ladder.svg (hero, README after "In plain words")

Point: the proved bound falls along the whole ladder, under 2 log2(m)/m, and the old wall at m = 320 was the height.

Caption (README): The proved bound on the heat dial of Sym^m Delta for every m from 1 to 20000 (log-log). Blue: fixed
height 17 (m = 1 to 280). Green: the height rises with m (m = 281 to 20000; height 35/2 at m = 281, 30 at m = 20000).
Dashed: 2 log2(m)/m, which every bound from m = 2 on lies below. Orange: the old wall, where height 17 is certified to
fail (m = 320); degrees 281-319 were not run at height 17. Pink diamonds: four sealed points past the wall at raised
heights (m = 320 at heights 19, 35/2 and 513/20; m = 453 at height 20). The red line is de Bruijn's 1/2.

Alt text: Log-log plot of the proved heat-dial bound against the power m from 1 to 20000: a blue curve at fixed height
up to m = 280, a green curve with rising height from 281 to 20000, both just under the dashed curve 2 log2(m)/m; a
shaded band at 281 to 319 and a vertical line at m = 320 mark where height 17 stops, with four pink diamonds past it.

Sources:
- blue and green curves: `data/delta_powers_c.csv`, column `c_m_upper`, split by `height_eta0` (17 or not)
- heights 35/2 (m = 281) and 30 (m = 20000): `data/delta_powers_c.csv`, column `height_eta0`
- dashed curve: the function 2 log2(m)/m (the law scored in the rate run and checked by `tools/build_data.py`)
- m = 320 failure at height 17: `data/headline.json`, `S0_320_h17_lower` (from `final.log` item B.2) and `wall`
- pink diamonds and their heights: `data/headline.json`, `wall` entries with a value of `c`
- label "m = 20000: below 0.00136481": `data/headline.json`, `c_20000`; label "Delta (m = 1): 0.49201": `T_1`
- 1/2: de Bruijn's bound in this normalisation (paper, section 2)

## rate_ratio.svg (paper and README data section)

Point: c_m m / log2(m) stays below 2 at every degree; its largest value is 1.9142343 at m = 19483.

Caption: The upper value of c_m m / log2(m) for m = 2 to 20000 (log scale in m). Blue: height 17; green: height rising
with m. The dashed line is 2, the law; the dot marks the largest value, 1.9142343 at m = 19483. The saw-tooth comes
from the height steps: within one step the bound falls like 1/m.

Alt text: A curve of c_m times m over log2 m, rising from about 0.9 at small m to about 1.91 at m = 20000 with a
saw-tooth pattern, always below the dashed line at 2.

Sources:
- curve: `data/delta_powers_c.csv`, column `c_m_times_m_over_log2m_upper`
- 1.9142343 and 19483: `data/headline.json`, `rate_max_281_20000` and `rate_argmax` (from `T2_table.json` `rate_max`,
  checked against the verdict item RATE)
