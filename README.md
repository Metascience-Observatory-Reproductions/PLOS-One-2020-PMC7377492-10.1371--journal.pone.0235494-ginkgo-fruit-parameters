# Reproducing data in "The vibrational response of simulated Ginkgo biloba fruit based on their frequency spectrum characteristics" with a random number generator

**Summary**

- S1 Data Table 1 lists weight, stalk length, long axis and minor axis for 100 numbered Ginkgo fruits. 350 of its 400 measurement cells equal MATLAB's default random stream: `randn` after `rng(0)`, scaled and rounded. All four columns are covered: 91, 95, 86 and 78 of 100 cells.
- Each column is a window of 100 consecutive draws, `a + b·z`. The centres `a` are 7.8, 35, 27 and 23. These are the weight and dimensions the paper gives for its 3D-printed "simulated fruit". The scales `b` are 0.4, 2, 0.5 and 0.5.
- The paper presents the table as measurements of "100 Ginkgo biloba fruits in their mature phase (mid-September) on four Ginkgo biloba trees in the field". The paper says these measurements are shown in Fig 2. We found no statement that the values were simulated.
- The other 50 cells differ from the generated value. In every one of them the printed value is nearer the column's centre than the generated value. These cells include 14 of the 20 draws that lie more than 2 SD from the centre.
- Fig 2 plots histograms of the four columns. The weight histogram equals the S1 Data column in all 9 bars. The other three panels differ from the S1 Data columns in 6 of 11, 7 of 8 and 7 of 10 bars.

## Paper

Yan Xuan, Linyun Xu, Guanhua Liu, Jie Zhou. "The vibrational response of simulated Ginkgo biloba fruit based on their frequency spectrum characteristics". *PLoS ONE* 15(7): e0235494 (2020). [doi:10.1371/journal.pone.0235494](https://doi.org/10.1371/journal.pone.0235494) · [Europe PMC PMC7377492](https://europepmc.org/article/PMC/PMC7377492)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article at [doi.org/10.1371/journal.pone.0235494](https://doi.org/10.1371/journal.pone.0235494) (or [Europe PMC](https://europepmc.org/article/PMC/PMC7377492)). Download its only supporting file, **S1 Data** (`pone.0235494.s001.docx`, "Minimal Data Set"). The first table in that Word file is "Table 1. The main parameters of the Ginkgo fruit". It has columns `Number`, `Weight/mg`, `Length of the stalk/mm`, `Length of long axis/mm` and `Length of minor axis/mm`, and rows 1–100. `s1_data_table1_fruit_parameters.csv` in this repository is a transcription of all 100 rows, so you can check it against the Word file.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/PLOS-One-2020-PMC7377492-10.1371--journal.pone.0235494-ginkgo-fruit-parameters.git
   cd PLOS-One-2020-PMC7377492-10.1371--journal.pone.0235494-ginkgo-fruit-parameters
   ```
3. **Install.** You need Python 3 and NumPy (SciPy for `checks.py`):
   ```
   pip install -r requirements.txt
   ```
   `replay.py` rebuilds MATLAB's `randn` from the raw output of the Mersenne Twister. It takes that output from NumPy's legacy `RandomState` with seed 5489, the generator behind MATLAB's `rng(0)`; this stream has not changed between NumPy versions. For `replay.m` you need MATLAB or GNU Octave.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Weight/mg                 draws 5200-5299  7.8 + 0.4 z, 2 dp:  91 of 100 cells reproduced
   Length of the stalk/mm    draws 5300-5399  35 + 2 z, 1 dp:  95 of 100 cells reproduced
   Length of long axis/mm    draws 6700-6799  27 + 0.5 z, 1 dp:  86 of 100 cells reproduced
   Length of minor axis/mm   draws 6800-6899  23 + 0.5 z, 1 dp:  78 of 100 cells reproduced
   50 cells not reproduced, all of them listed in EXPECTED_NOT_REPRODUCED
   350 of 350 claimed cells reproduced (MATLAB randn after rng(0), seed 5489; 400 cells in the table)
   ```
   Success is the last line `350 of 350 claimed cells reproduced ...` with exit status 0. The script fails if any cell outside its list of 50 differs, or if one of the 50 starts to agree. It writes `compare.csv` with the published value, the exact generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** In MATLAB:
   ```matlab
   rng(0);
   z = randn(5205, 1);
   round((7.8 + 0.4 * z(5201:5205)) * 100)' / 100
   ```
   MATLAB prints `7.5800    7.2600    8.0900    7.4300    8.2100`. These are taken from draws that the `rngdetect` replay kit exported from MATLAB itself; `replay.py` and `replay.m` give the same five values. They equal the first five weights of S1 Data Table 1:

   | S1 Data Table 1 cell | published | MATLAB |
   |---|---|---|
   | Fruit 1, Weight/mg | 7.58 | 7.58 |
   | Fruit 2, Weight/mg | 7.26 | 7.26 |
   | Fruit 3, Weight/mg | 8.09 | 8.09 |
   | Fruit 4, Weight/mg | 7.43 | 7.43 |
   | Fruit 5, Weight/mg | 8.21 | 8.21 |

   GNU Octave's own `randn` is a different algorithm, so this snippet gives other numbers in Octave; use `replay.m` there.
6. **The other language.** `octave --no-gui --quiet replay.m` (or `replay` in MATLAB) prints as its last line `350 of 350 claimed cells reproduced (400 cells in the table).`

## Dataset

S1 Data is headed "Minimal Data Set". Its Table 1, "The main parameters of the Ginkgo fruit", has one row per fruit (1–100), with weight printed to 2 decimals and three lengths printed to 1 decimal.

The paper describes these values in section 2.2 ("The production process of the simulated Ginkgo biloba fruit and verifying its feasibility"):

> "The average parameter values of the fruit were obtained by measuring weight, length of the stalk, length of the long axis and length of the minor axis (...) of 100 Ginkgo biloba fruits in their mature phase (mid-September) on four Ginkgo biloba trees in the field. The weight, length of the stalk, length of the long axis and length of the minor axis of fruits were shown in Fig 2. The distributions in figure were fitted by Gaussian curve, respectively."

> "The weight, length of the stalk, length of the long axis and length of the minor axis of the simulated fruit were determined by the mean of the four distributions above. A simulated fruit with a long axis of 27 mm, a minor axis of 23 mm, a stalk length of 35 mm, and a weight of 7.8 g was re-made by the method of 3D printing."

Data availability: "All relevant data are within the paper and its Supporting Information files."

In this paper "simulated fruit" means the 3D-printed replacement fruit used in the vibration tests; it does not refer to simulated data. We found no sentence in the article that calls the 100 fruit measurements simulated, generated or illustrative.

## Finding

The whole table, as MATLAB code (the program the stream positions imply: one seed, one call to `randn`, four windows):

```matlab
% S1 Data Table 1: 100 fruits, four columns, from one stream of MATLAB's default generator
rng(0);                      % Mersenne Twister, seed 0 (the same stream as rng('default'))
z = randn(6900, 1);          % 6,900 standard normal draws

fruit = (1:100)';            % column "Number"

% Weight/mg: draws 5201-5300, mean 7.8, SD 0.4, two decimals
weight = round((7.8 + 0.4 * z(5201:5300)) * 100) / 100;

% Length of the stalk/mm: draws 5301-5400, mean 35, SD 2, one decimal
stalk = round((35 + 2 * z(5301:5400)) * 10) / 10;

% Length of long axis/mm: draws 6701-6800, mean 27, SD 0.5, one decimal
long_axis = round((27 + 0.5 * z(6701:6800)) * 10) / 10;

% Length of minor axis/mm: draws 6801-6900, mean 23, SD 0.5, one decimal
minor_axis = round((23 + 0.5 * z(6801:6900)) * 10) / 10;

table1 = [fruit, weight, stalk, long_axis, minor_axis];
dlmwrite('table1_generated.csv', table1, 'precision', '%.2f');
```

- **Distributions.** Each column is normal: weight 7.8 ± 0.4, stalk 35 ± 2, long axis 27 ± 0.5, minor axis 23 ± 0.5 (mean ± SD), rounded to the printed decimals. Fruit *k* takes the *k*-th draw of each window.
- **Stream positions** (MATLAB 1-based): weight 5201–5300 and stalk 5301–5400 are adjacent. Long axis 6701–6800 and minor axis 6801–6900 are adjacent. Draws 1–5200 and 5401–6700 are used by nothing in the paper that we found.
- **Reproduced cells:** weight 91, stalk 95, long axis 86, minor axis 78 of 100 each; 350 of 400 in all. The screen reported 151 cells in the weight and stalk columns. The two axis columns and the remaining weight and stalk cells were found with `window_search.py`, which slides each column over the first 16,000 draws. Each column's own offset stands alone: the best other offset reproduces at most 6, 8, 18 and 17 cells. With the column's own offset fixed, the round constants above beat every other `(a, b)` on a grid in steps of 0.01 (0.05 for the stalk).
- **No derived columns.** The table has none.
- **Disclosure.** The paper does not say that the values were simulated (see "Dataset").

To run and check it, see "How to reproduce".

## Published vs generated values

Built from `compare.csv` by `readme_tables.py`; generated values are rounded as printed, and those that differ from the published cell are in bold.

<table>
<tr><th rowspan="2">Number</th><th colspan="2">Weight/mg</th><th colspan="2">Length of the stalk/mm</th><th colspan="2">Length of long axis/mm</th><th colspan="2">Length of minor axis/mm</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>7.58</td><td>7.58</td><td>37.4</td><td>37.4</td><td>26.9</td><td>26.9</td><td>22.7</td><td><b>22.3</b></td></tr>
<tr><td>2</td><td>7.26</td><td>7.26</td><td>36.5</td><td>36.5</td><td>27.0</td><td>27.0</td><td>23.0</td><td><b>23.3</b></td></tr>
<tr><td>3</td><td>8.09</td><td>8.09</td><td>36.0</td><td>36.0</td><td>27.0</td><td><b>26.2</b></td><td>22.9</td><td><b>22.7</b></td></tr>
<tr><td>4</td><td>7.43</td><td>7.43</td><td>36.6</td><td>36.6</td><td>26.4</td><td>26.4</td><td>22.9</td><td>22.9</td></tr>
<tr><td>5</td><td>8.21</td><td>8.21</td><td>34.9</td><td>34.9</td><td>26.8</td><td>26.8</td><td>22.7</td><td>22.7</td></tr>
<tr><td>6</td><td>7.66</td><td>7.66</td><td>34.9</td><td>34.9</td><td>26.9</td><td>26.9</td><td>23.0</td><td>23.0</td></tr>
<tr><td colspan="9">fruits 7-94: see <code>compare.csv</code></td></tr>
<tr><td>95</td><td>7.99</td><td>7.99</td><td>34.4</td><td>34.4</td><td>27.6</td><td>27.6</td><td>23.7</td><td>23.7</td></tr>
<tr><td>96</td><td>6.96</td><td>6.96</td><td>36.7</td><td>36.7</td><td>27.4</td><td>27.4</td><td>22.5</td><td>22.5</td></tr>
<tr><td>97</td><td>7.74</td><td>7.74</td><td>34.3</td><td>34.3</td><td>26.0</td><td>26.0</td><td>22.8</td><td>22.8</td></tr>
<tr><td>98</td><td>7.07</td><td>7.07</td><td>34.8</td><td>34.8</td><td>26.4</td><td>26.4</td><td>23.1</td><td>23.1</td></tr>
<tr><td>99</td><td>7.87</td><td>7.87</td><td>37.5</td><td>37.5</td><td>26.6</td><td>26.6</td><td>23.0</td><td><b>22.8</b></td></tr>
<tr><td>100</td><td>8.11</td><td>8.11</td><td>33.9</td><td>33.9</td><td>26.8</td><td>26.8</td><td>22.7</td><td>22.7</td></tr>
</table>

## Figure 2 compared with S1 Data

Fig 2 is a raster image of four histograms (Number of fruits against each parameter), each with a fitted Gaussian curve. `make_overlays.py` reads every bar height off the image, using each panel's own axis ticks. It then compares them with histograms of the S1 Data columns in the same bins (written to `figure_comparison.csv`). Bar heights read off the image come within 0.03 of a whole count. A bar "agrees" when the S1 Data count is within ±0.25 of it.

| panel (position) | column | bars | bars equal to S1 Data | fruits reproduced by the generator |
|---|---|---|---|---|
| Fig 2a (top left) | Weight/mg | 9 | 9 | 91 of 100 |
| Fig 2b (top right) | Length of long axis/mm | 11 | 5 | 86 of 100 |
| Fig 2c (bottom left) | Length of minor axis/mm | 8 | 1 | 78 of 100 |
| Fig 2d (bottom right) | Length of the stalk/mm | 10 | 3 | 95 of 100 |

- **Fig 2a (weight)** plots the S1 Data column: all 9 bars (2, 5, 6, 13, 23, 25, 14, 11, 1) equal its histogram.
- **Fig 2b (long axis)** differs in 6 of 11 bars by 1–3 fruits. The figure has one fruit in [25.8, 26.0), where S1 Data has none (its minimum is 26.0). It has 16 fruits in [26.6, 26.8), where S1 Data has 13.
- **Fig 2c (minor axis)** differs in 7 of 8 bars by 1–4 fruits, for example 15 against 11 in [22.6, 22.8) and 16 against 19 in [23.2, 23.4).
- **Fig 2d (stalk)** differs in 7 of 10 bars by 1–2 fruits. The figure has one fruit in [30, 31), where S1 Data has none (its minimum is 31.0).
- All four figure histograms total 100 fruits. A histogram that takes the generator's unrounded value for each reproduced fruit, and the printed value for the other fruits, matches the figure in 9, 7, 2 and 8 bars respectively (`checks.py`, observation 5).

## Figure overlays

Left: the panel as published. Right: the same panel with the S1 Data histogram drawn on top in the panel's own coordinates. Red boxes count the fruits whose value `replay.py` reproduces; blue boxes, stacked above them, count the column's other fruits. The number over each bar is the S1 Data count.

![Fig. 2a: published, and with the S1 Data values drawn on top](overlays/figure_2a_overlay.png)

Fig. 2 of Xuan et al. 2020 (CC BY 4.0), with the S1 Data values drawn on top.

![Fig. 2b: published, and with the S1 Data values drawn on top](overlays/figure_2b_overlay.png)

Fig. 2 of Xuan et al. 2020 (CC BY 4.0), with the S1 Data values drawn on top.

![Fig. 2c: published, and with the S1 Data values drawn on top](overlays/figure_2c_overlay.png)

Fig. 2 of Xuan et al. 2020 (CC BY 4.0), with the S1 Data values drawn on top.

![Fig. 2d: published, and with the S1 Data values drawn on top](overlays/figure_2d_overlay.png)

Fig. 2 of Xuan et al. 2020 (CC BY 4.0), with the S1 Data values drawn on top.

## Supporting observations (`python checks.py`)

1. **Column summaries.** Means (SD) of the 100 printed values: weight 7.777 (0.347), stalk 34.784 (1.880), long axis 26.923 (0.379), minor axis 23.016 (0.328). The Gaussian centres printed in Fig 2 are 7.82, 34.703, 26.95 and 23.012.
2. **The generator's centres are the 3D-printed fruit's dimensions.** `a` = 7.8, 35, 27, 23 equal the paper's "long axis of 27 mm, a minor axis of 23 mm, a stalk length of 35 mm, and a weight of 7.8 g". The paper says these dimensions "were determined by the mean of the four distributions". The weight column is headed "Weight/mg" while the text gives the weight in grams.
3. **The 50 differing cells.** In every one (9, 5, 14 and 22 per column) the printed value is nearer the column's centre than the generated value. Of the 20 draws in the four windows that lie more than 2 SD from the centre, 14 are in differing cells. As a result the printed SDs (0.347, 1.880, 0.379, 0.328) are smaller than those of the generated windows (0.402, 1.984, 0.495, 0.464). The printed ranges are also narrower: weight 6.84–8.41 against 6.745–8.752 generated, and minor axis 22.2–23.7 against 22.021–24.114.
4. **Repeated neighbours.** Three pairs of adjacent fruits print the same value, and in each pair neither cell reproduces: weight 64 and 65 (7.82; generated 8.219 and 7.724); stalk 44 and 45 (35.4; generated 34.441 and 33.433); minor axis 20 and 21 (22.9; generated 22.501 and 22.200).
5. **Fig 2 bar heights** against the S1 Data histograms: see "Figure 2 compared with S1 Data". With bins closed on the right instead, (lo, hi], the S1 Data matches 7, 4, 2 and 4 bars.
6. **Fig 2 Gaussian curves.** A fit of `y0 + A·exp(−(x−xc)²/(2w²))` to each panel's bar heights at the bin centres reproduces the stalk panel's printed curve exactly (centre 34.703, width 1.805). For the other panels it gives centre and width 7.827/0.277 (printed 7.82/0.319), 26.949/0.340 (26.95/0.356) and 23.016/0.284 (23.012/0.335).

## Not explained

- **50 of 400 cells** do not equal the generated value at their position. `readme_tables.py` lists them (fruit: published / generated, rounded as printed):
  - `Weight/mg` (9): 33: 7.34 / 6.74; 37: 7.75 / 8.75; 62: 7.32 / 6.82; 64: 7.82 / 8.22; 65: 7.82 / 7.72; 66: 7.63 / 8.03; 80: 8.36 / 8.56; 83: 7.67 / 8.67; 90: 8.41 / 8.61
  - `Length of the stalk/mm` (5): 11: 33.4 / 30.4; 36: 36.6 / 30.6; 40: 39.4 / 40.4; 44: 35.4 / 34.4; 45: 35.4 / 33.4
  - `Length of long axis/mm` (14): 3: 27.0 / 26.2; 9: 26.9 / 27.3; 14: 26.9 / 25.9; 25: 26.9 / 26.8; 26: 26.7 / 27.9; 39: 27.1 / 27.6; 42: 26.7 / 26.1; 43: 26.9 / 27.5; 46: 26.7 / 27.5; 55: 26.5 / 28.5; 61: 27.1 / 25.5; 65: 27.4 / 27.5; 73: 27.1 / 27.7; 94: 27.0 / 28.0
  - `Length of minor axis/mm` (22): 1: 22.7 / 22.3; 2: 23.0 / 23.3; 3: 22.9 / 22.7; 7: 23.2 / 23.7; 8: 22.7 / 22.1; 15: 22.8 / 22.4; 20: 22.9 / 22.5; 21: 22.9 / 22.2; 26: 23.3 / 23.8; 32: 23.5 / 23.8; 36: 22.9 / 22.7; 41: 22.7 / 22.3; 44: 23.6 / 23.9; 47: 23.2 / 22.2; 49: 22.8 / 22.3; 51: 22.8 / 22.6; 56: 23.1 / 24.1; 59: 22.5 / 22.0; 69: 22.9 / 22.3; 82: 23.0 / 24.0; 85: 22.9 / 22.1; 99: 23.0 / 22.8

  Many differ from the generated value in one digit (for example 8.75 → 7.75, 30.4 → 33.4). Possible explanations include cells edited after generation, or cells that are real measurements; neither can be told apart from the table.
- **Fig 2b–d** do not equal histograms of the S1 Data columns (see "Figure 2 compared with S1 Data"). They come closer when the generator's unrounded values are used for the reproduced fruits, but they are not equal to that either.
- **Gaussian curves of Fig 2a–c** are not reproduced exactly by a fit to the panels' own bars (observation 6). The fit may have used other bins or weights.
- **Draws 1–5200 and 5401–6700** of the stream are not used by anything in the paper that we found.

## Open checks

- **The screen does not detect the two axis columns.** `rngdetect screen --deep` with its MATLAB index (1,105 seeds, 16,000 draws each) reports no hit for them (`screen/axes_screen_matlab/`). Values at one decimal on a scale of 0.5 carry little information per cell, and the differing cells break the runs. The evidence for these two columns is `replay.py` together with `window_search.py`. A person may want to confirm that this is enough.
- The paper's other numerical tables (Table 2, maximum displacement of real and simulated fruit; Table 3, accelerations; S1 Data Table 2, frequency spectra) had no hits in the automated screen; they were not searched against draws 1–5200 or 5401–6700 by hand.
- No earlier version (thesis, preprint or conference paper) by the authors was located or compared.

## Technical notes

- MATLAB's `randn` uses a 256-layer ziggurat on the Mersenne Twister. `replay.py` rebuilds it on the raw 32-bit words of `numpy.random.RandomState(5489)`. Over draws 0–6899 it agrees with a MATLAB R2026b export to within 6e-15. `replay.m` calls MATLAB's own `randn`; in Octave it loads `mt19937_seed5489_state.txt` into `zig_randn_from_state.m`, because Octave's own `randn` is a different algorithm.
- Stream positions in `replay.py` are 0-based (5200–5299 is MATLAB's `z(5201:5300)`).

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-22).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | S1 Data `pone.0235494.s001.docx` [table 1], column 'Length of the stalk/mm' | `matlab:normal`, seed 0, value = `35 + 2 * draw` | — | 5345–5399 | 55 of 55 |
| F1B2 | S1 Data `pone.0235494.s001.docx` [table 1], column 'Weight/mg' | `matlab:normal`, seed 0, value = `7.8 + 0.4 * draw` | — | 5200–5231 | 32 of 32 |
| F1B3 | S1 Data `pone.0235494.s001.docx` [table 1], column 'Weight/mg' | `matlab:normal`, seed 0, value = `7.8 + 0.4 * draw` | — | 5237–5260 | 24 of 24 |
| F1B4 | S1 Data `pone.0235494.s001.docx` [table 1], column 'Length of the stalk/mm' | `matlab:normal`, seed 0, value = `35 + 2 * draw` | — | 5311–5334 | 24 of 24 |
| F1B5 | S1 Data `pone.0235494.s001.docx` [table 1], column 'Weight/mg' | `matlab:normal`, seed 0, value = `7.8 + 0.4 * draw` | — | 5283–5299 | 16 of 16 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values of MATLAB's `randn` (one ziggurat value per draw; see Technical notes).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `s1_data_table1_fruit_parameters.csv` | S1 Data Table 1, transcribed (100 fruits, 4 columns) |
| `replay.py` | regenerates the table with NumPy (MATLAB `randn` rebuilt); writes `compare.csv` |
| `replay.m`, `zig_randn_from_state.m`, `mt19937_seed5489_state.txt` | the same in MATLAB / GNU Octave |
| `compare.csv` | published, generated and difference for every cell |
| `window_search.py` | slides each column over 16,000 draws and over a grid of constants |
| `checks.py` | summaries, the differing cells, Fig 2 bar and curve checks |
| `make_overlays.py` | reads Fig 2's bars from the article PDF, writes `figure_comparison.csv` and `overlays/` |
| `figure_comparison.csv` | Fig 2 bar heights and S1 Data counts per bin |
| `overlays/figure_2a_overlay.png` to `figure_2d_overlay.png` | Fig 2 panels with the S1 Data histograms drawn on top |
| `readme_tables.py` | prints the README tables from `compare.csv` |
| `screen/` | input and output of the `rngdetect` screen (MATLAB index) of the two axis columns: no hit |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python window_search.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This study was supported by the National Key Research and Development Plan of China (Grant No. 2016YFD0701501), the Postgraduate Research & Practice Innovation Program of Jiangsu Province (Grant No. KYCX17_0862)."
