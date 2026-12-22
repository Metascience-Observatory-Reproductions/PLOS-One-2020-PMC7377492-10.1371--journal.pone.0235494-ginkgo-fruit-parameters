"""Regenerate Table 1 of S1 Data ("The main parameters of the Ginkgo fruit", 100 fruits) of
Xuan, Xu, Liu & Zhou, "The vibrational response of simulated Ginkgo biloba fruit based on their
frequency spectrum characteristics", PLoS ONE 15(7): e0235494 (2020),
https://doi.org/10.1371/journal.pone.0235494, from MATLAB's default random stream.

One stream of standard normal draws, z = randn after rng(0) / rng('default') (the Mersenne Twister
seeded with 5489, MATLAB's ziggurat transform for randn), is read at four windows of 100 draws:

    Weight/mg               = round(7.8 + 0.4 * z(5201:5300), 2)    (MATLAB 1-based indices)
    Length of the stalk/mm  = round(35  + 2   * z(5301:5400), 1)
    Length of long axis/mm  = round(27  + 0.5 * z(6701:6800), 1)
    Length of minor axis/mm = round(23  + 0.5 * z(6801:6900), 1)

Fruit number k (1-100) takes the k-th draw of each window.  50 of the 400 cells do not equal the
generated value; they are listed in EXPECTED_NOT_REPRODUCED and the script fails if any other
cell differs (or if one of those starts to agree).

MATLAB's randn has no public specification, so it is re-implemented below on the raw 32-bit
outputs of the Mersenne Twister (NumPy's legacy RandomState with seed 5489 supplies them).  It
agrees with MATLAB's own randn to about 1e-14; replay.m uses MATLAB's randn directly.

Run:  python replay.py     (needs only numpy)
Writes compare.csv: for every fruit and column, the published value, the generated value
(exact, before rounding) and the difference.
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "s1_data_table1_fruit_parameters.csv"
N_DRAWS = 6900          # draws 0 .. 6899 (0-based) are read; the last window ends at 6899

# column header, first stream position (0-based), a, b, printed decimals:  value = a + b * z
COLUMNS = [
    ("Weight/mg", 5200, 7.8, 0.4, 2),
    ("Length of the stalk/mm", 5300, 35.0, 2.0, 1),
    ("Length of long axis/mm", 6700, 27.0, 0.5, 1),
    ("Length of minor axis/mm", 6800, 23.0, 0.5, 1),
]

# fruit numbers whose printed value is not the generated value (see README, "Not explained")
EXPECTED_NOT_REPRODUCED = {
    "Weight/mg": [33, 37, 62, 64, 65, 66, 80, 83, 90],
    "Length of the stalk/mm": [11, 36, 40, 44, 45],
    "Length of long axis/mm": [3, 9, 14, 25, 26, 39, 42, 43, 46, 55, 61, 65, 73, 94],
    "Length of minor axis/mm": [1, 2, 3, 7, 8, 15, 20, 21, 26, 32, 36, 41, 44, 47, 49, 51, 56,
                                59, 69, 82, 85, 99],
}

# ---------------------------------------------------------------- MATLAB randn (ziggurat on MT19937)
R_TAIL = 3.6541528853610088        # start of the tail (Marsaglia & Tsang, 256 layers)


def _ziggurat_tables():
    M = 2.0 ** 52
    v = R_TAIL * math.exp(-R_TAIL ** 2 / 2) + math.sqrt(math.pi / 2) * math.erfc(R_TAIL / math.sqrt(2))
    w, k, f = [0.0] * 256, [0.0] * 256, [0.0] * 256
    x1 = R_TAIL
    w[255], f[255] = x1 / M, math.exp(-0.5 * x1 * x1)
    k[0], w[0], f[0] = int(x1 * f[255] / v * M), v / f[255] / M, 1.0
    for i in range(254, 0, -1):
        x = math.sqrt(-2 * math.log(v / x1 + f[i + 1]))
        k[i + 1], w[i], f[i] = int(x / x1 * M), x / M, math.exp(-0.5 * x * x)
        x1 = x
    k[1] = 0.0
    return w, k, f


def matlab_randn(n, seed=5489):
    """n draws of MATLAB's randn after rng('default') (seed 5489).  Per draw: two 32-bit words a, b;
    layer = (b >> 24) + 1 mod 256; mantissa = ((a >> 3) << 24 | b & 0xFFFFFF) - 2**52 (53 bits,
    signed); accepted when below the layer's bound, else a wedge test with one 53-bit uniform
    (two words) or, in the base layer, the tail algorithm (two uniforms per try)."""
    w, k, f = _ziggurat_tables()
    words = np.random.RandomState(seed).randint(0, 2 ** 32, size=int(n * 2.4) + 400, dtype=np.uint32)
    words = [int(x) for x in words]
    pos = 0

    def nxt():
        nonlocal pos
        pos += 1
        return words[pos - 1]

    def u53():
        a, b = nxt() >> 5, nxt() >> 6
        return (a * 67108864.0 + b) / 9007199254740992.0

    out = np.empty(n)
    for j in range(n):
        while True:
            a, b = nxt(), nxt()
            layer = ((b >> 24) + 1) & 255
            q = (((a >> 3) << 24) | (b & 0xFFFFFF)) - 2 ** 52
            x = q * w[layer]
            if abs(q) < k[layer]:
                break
            if layer == 0:                                   # tail
                while True:
                    xx, yy = -math.log(u53()) / R_TAIL, -math.log(u53())
                    if yy + yy >= xx * xx:
                        break
                x = (R_TAIL + xx) if q > 0 else -(R_TAIL + xx)
                break
            if f[layer] + u53() * (f[layer - 1] - f[layer]) < math.exp(-0.5 * x * x):
                break
        out[j] = x
    return out




def main():
    z = matlab_randn(N_DRAWS)
    rows = list(csv.DictReader(open(DATA, encoding="utf-8")))
    out_rows = [{"Number": r["Number"]} for r in rows]
    total_ok, total, problems = 0, 0, []
    for col, start, a, b, dec in COLUMNS:
        n_ok = 0
        mismatched = []
        for i, r in enumerate(rows):
            published_text = r[col]
            generated = a + b * z[start + i]
            printed = f"{generated:.{dec}f}"
            same = printed == published_text
            n_ok += same
            if not same:
                mismatched.append(int(r["Number"]))
            d = float(published_text) - generated
            out_rows[i][f"{col}_published"] = published_text
            out_rows[i][f"{col}_generated"] = repr(float(generated))
            out_rows[i][f"{col}_diff"] = "0" if d == 0 else f"{d:.2e}"
        expected = EXPECTED_NOT_REPRODUCED[col]
        if mismatched != expected:
            problems.append(f"{col}: not reproduced {mismatched}, expected {expected}")
        lo, hi = start, start + len(rows) - 1
        print(f"{col:<25} draws {lo}-{hi}  {a:g} + {b:g} z, {dec} dp:  "
              f"{n_ok} of {len(rows)} cells reproduced")
        total_ok += n_ok
        total += len(rows)

    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out_rows[0]))
        w.writeheader()
        w.writerows(out_rows)

    n_listed = sum(len(v) for v in EXPECTED_NOT_REPRODUCED.values())
    print(f"{total - total_ok} cells not reproduced, all of them listed in EXPECTED_NOT_REPRODUCED"
          if not problems else "UNEXPECTED: " + "; ".join(problems))
    print(f"{total_ok} of {total - n_listed} claimed cells reproduced "
          f"(MATLAB randn after rng(0), seed 5489; {total} cells in the table)")
    return 0 if not problems and total_ok == total - n_listed else 1


if __name__ == "__main__":
    sys.exit(main())
