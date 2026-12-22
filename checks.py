"""Consistency checks that need no generator.  Reads the transcribed S1 Data table, compare.csv
(written by replay.py) and figure_comparison.csv (written by make_overlays.py).

Run:  python checks.py
"""

import csv
from pathlib import Path

import numpy as np
from scipy.optimize import curve_fit

HERE = Path(__file__).resolve().parent
data = list(csv.DictReader(open(HERE / "s1_data_table1_fruit_parameters.csv", encoding="utf-8")))
comp = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
figc = list(csv.DictReader(open(HERE / "figure_comparison.csv", encoding="utf-8")))

# column, generator constants a and b (replay.py), value the paper gives for the 3D-printed fruit
# ("a long axis of 27 mm, a minor axis of 23 mm, a stalk length of 35 mm, and a weight of 7.8 g"),
# Fig 2 Gaussian fit (centre, width) printed in each panel, and Fig 2 bins (first edge, width)
COLS = [
    ("Weight/mg", 7.8, 0.4, 7.8, (7.82, 0.319), (6.8, 0.2)),
    ("Length of the stalk/mm", 35.0, 2.0, 35.0, (34.703, 1.805), (30.0, 1.0)),
    ("Length of long axis/mm", 27.0, 0.5, 27.0, (26.95, 0.356), (25.8, 0.2)),
    ("Length of minor axis/mm", 23.0, 0.5, 23.0, (23.012, 0.335), (22.2, 0.2)),
]
n_obs = 0


def obs(title):
    global n_obs
    n_obs += 1
    print(f"\n{n_obs}. {title}")


pub = {c[0]: np.array([float(r[c[0]]) for r in data]) for c in COLS}
gen = {c[0]: np.array([float(r[f"{c[0]}_generated"]) for r in comp]) for c in COLS}
dec = {"Weight/mg": 2}
rep = {c: np.array([f"{g:.{dec.get(c, 1)}f}" == r[c] for g, r in zip(gen[c], data)]) for c in pub}

obs("Summary of each column (100 fruits) against the paper's values")
print(f"   {'column':<25} {'mean':>7} {'SD':>6} {'min':>6} {'max':>6}   paper's 3D-printed fruit   Fig 2 fit centre, width")
for col, a, b, paper, (fc, fw), _ in COLS:
    y = pub[col]
    print(f"   {col:<25} {y.mean():7.3f} {y.std(ddof=1):6.3f} {y.min():6.2f} {y.max():6.2f}   {paper:<25g}  {fc:g}, {fw:g}")

obs("The generator's centres equal the paper's dimensions of the 3D-printed fruit")
for col, a, b, paper, _, _ in COLS:
    print(f"   {col:<25} generator a = {a:g}, b = {b:g};  paper: {paper:g}  -> {'equal' if a == paper else 'differ'}")
print('   Units: the column header says "Weight/mg"; the text gives the fruit weight as "7.8 g".')

obs("Cells that do not reproduce, and the generated values they replace")
for col, a, b, *_ in COLS:
    y, g, ok = pub[col], gen[col], rep[col]
    z = (g - a) / b
    bad = np.where(~ok)[0]
    toward = int(np.sum(np.abs(y[bad] - a) < np.abs(g[bad] - a)))
    big = np.abs(z) > 2
    print(f"   {col:<25} {len(bad):2d} of 100 differ; for {toward} of them the printed value is nearer "
          f"the centre {a:g} than the generated one;")
    print(f"   {'':<25} generated draws with |z| > 2: {int(big.sum())}, of which {int((big & ~ok).sum())} "
          f"are among the differing cells")
    print(f"   {'':<25} SD printed {y.std(ddof=1):.3f}, SD of the 100 generated values {g.std(ddof=1):.3f}; "
          f"range printed {y.min():g}-{y.max():g}, generated {g.min():.3f}-{g.max():.3f}")
all_bad = sum(int((~rep[c]).sum()) for c in rep)
all_big = sum(int((np.abs((gen[c] - a) / b) > 2).sum()) for c, a, b, *_ in COLS)
big_bad = sum(int(((np.abs((gen[c] - a) / b) > 2) & ~rep[c]).sum()) for c, a, b, *_ in COLS)
print(f"   All four columns: {all_bad} of 400 cells differ (12.5%); of the {all_big} draws with |z| > 2, "
      f"{big_bad} are in differing cells")

obs("Repeated adjacent values")
for col in pub:
    y = pub[col]
    for i in range(99):
        if data[i][col] == data[i + 1][col] and not rep[col][i] and not rep[col][i + 1]:
            print(f"   {col}: fruits {i + 1} and {i + 2} both print {data[i][col]}; "
                  f"generated {gen[col][i]:.3f} and {gen[col][i + 1]:.3f} (neither cell reproduces)")


def hist(values, lo, w, k):
    idx = np.floor((np.asarray(values) - lo) / w + 1e-9).astype(int)
    return np.array([int((idx == i).sum()) for i in range(k)])


obs("Fig 2 bar heights (read off the image by make_overlays.py) against histograms of the columns")
print("   bins [lo, hi) as in figure_comparison.csv; 'unrounded' uses the generator's full-precision")
print("   value for reproduced cells and the printed value for the others")
print(f"   {'panel':<10} {'column':<25} {'bars':>4}  {'= S1 Data':>9}  {'= S1, (lo,hi] bins':>18}  {'= unrounded':>11}")
for col, a, b, paper, _, (lo, w) in COLS:
    rows = [r for r in figc if r["column"] == col]
    k = len(rows)
    fig = np.array([round(float(r["figure_bar_height"])) for r in rows])
    s1 = hist(pub[col], lo, w, k)
    idx_r = np.ceil((pub[col] - lo) / w - 1e-9).astype(int) - 1
    s1_right = np.array([int((idx_r == i).sum()) for i in range(k)])
    unr = hist(np.where(rep[col], gen[col], pub[col]), lo, w, k)
    print(f"   {rows[0]['panel']:<10} {col:<25} {k:4d}  {int((fig == s1).sum()):9d}  {int((fig == s1_right).sum()):18d}  "
          f"{int((fig == unr).sum()):11d}")
    print(f"   {'':<10} figure     {fig.tolist()}")
    print(f"   {'':<10} S1 Data    {s1.tolist()}")
    print(f"   {'':<10} unrounded  {unr.tolist()}")

obs("Gaussian curve printed in each Fig 2 panel, refitted to the panel's own bar heights")
f = lambda x, y0, A, xc, s: y0 + A * np.exp(-(x - xc) ** 2 / (2 * s * s))  # noqa: E731
for col, a, b, paper, (fc, fw), (lo, w) in COLS:
    rows = [r for r in figc if r["column"] == col]
    hts = np.array([round(float(r["figure_bar_height"])) for r in rows], float)
    x = lo + w * (np.arange(len(hts)) + 0.5)
    p, _ = curve_fit(f, x, hts, p0=[0, hts.max(), x.mean(), 2 * w])
    print(f"   {col:<25} refit centre {p[2]:.3f}, width {abs(p[3]):.3f}   printed {fc:g}, {fw:g}")
