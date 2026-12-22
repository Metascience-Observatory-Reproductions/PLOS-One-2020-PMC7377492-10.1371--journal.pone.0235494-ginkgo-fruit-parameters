"""How specific are the four windows of replay.py?

1. For each column of S1 Data Table 1, slide a window of 100 draws over the first 16,000 draws of
   MATLAB's randn after rng(0) and count the cells that round(a + b*z) reproduces at every offset,
   with the column's constants.  Prints the best offset and the best count at any other offset.
2. At the column's own offset, count reproduced cells over a grid of other constants a, b.

Uses matlab_randn from replay.py.  Run:  python window_search.py
"""

import csv
from pathlib import Path

import numpy as np

from replay import COLUMNS, DATA, matlab_randn

HERE = Path(__file__).resolve().parent
N = 16000

z = matlab_randn(N)
rows = list(csv.DictReader(open(DATA, encoding="utf-8")))
for col, start, a, b, dec in COLUMNS:
    y = np.array([float(r[col]) for r in rows])
    g = np.round(a + b * z, dec)
    win = np.lib.stride_tricks.sliding_window_view(g, len(y))
    hits = (np.abs(win - y) < 1e-9).sum(axis=1)
    best = int(hits.argmax())
    other = np.delete(hits, best)
    print(f"{col:<25} offsets 0-{N - len(y)}: best offset {best} ({hits[best]} of {len(y)} cells); "
          f"best other offset {int(other.argmax()) + (other.argmax() >= best)} "
          f"({other.max()} cells); median over offsets {np.median(hits):.0f}")

print()
grids = {
    "Weight/mg": (np.arange(7.70, 7.905, 0.01), np.arange(0.30, 0.505, 0.01)),
    "Length of the stalk/mm": (np.arange(34.5, 35.55, 0.05), np.arange(1.5, 2.55, 0.05)),
    "Length of long axis/mm": (np.arange(26.8, 27.205, 0.01), np.arange(0.20, 0.705, 0.01)),
    "Length of minor axis/mm": (np.arange(22.8, 23.205, 0.01), np.arange(0.20, 0.705, 0.01)),
}
for col, start, a0, b0, dec in COLUMNS:
    y = np.array([float(r[col]) for r in rows])
    zz = z[start:start + len(y)]
    res = []
    for a in grids[col][0]:
        for b in grids[col][1]:
            n = int((np.abs(np.round(a + b * zz, dec) - y) < 1e-9).sum())
            res.append((n, round(a, 3), round(b, 3)))
    res.sort(reverse=True)
    print(f"{col:<25} offset {start}, grid of {len(res)} (a, b): best a={res[0][1]:g}, b={res[0][2]:g} "
          f"({res[0][0]} cells); next best a={res[1][1]:g}, b={res[1][2]:g} ({res[1][0]} cells)")
