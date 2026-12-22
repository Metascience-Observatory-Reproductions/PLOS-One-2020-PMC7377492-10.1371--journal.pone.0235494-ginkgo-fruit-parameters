"""Compare Fig 2 of the article (four histograms of the 100 fruits) with S1 Data Table 1.

Reads the Fig 2 image from the article PDF (sources/10.1371--journal.pone.0235494.pdf, page 5, a
2220 x 1753 px JPEG), s1_data_table1_fruit_parameters.csv and compare.csv (written by replay.py).

For each of the four panels:
  * the height of every published bar is read off the image (top edge of the bar, converted to a
    count with the panel's own y-axis ticks);
  * the histogram of the S1 Data column is recomputed with the same bins (bin edges from the
    panel's x axis, each bin [lo, hi));
  * the two are compared bar by bar, and written to figure_comparison.csv;
  * overlays/figure_2<a-d>_overlay.png shows the panel as published and, next to it, the same
    panel with the S1 Data histogram drawn on top: red = fruits whose value replay.py reproduces,
    blue (stacked above) = the other fruits of the column.

Axis calibration uses only the figure's own tick marks (pixel positions measured on the image,
written below as constants).  Run:  python make_overlays.py   (python make_overlays.py --ticks
draws a short mark at each calibration tick, to check the calibration by eye).
"""

import csv
import sys
from pathlib import Path

import fitz  # PyMuPDF
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1371--journal.pone.0235494.pdf"
PAGE = 4                    # 0-based: page 5 of the PDF
DATA = HERE / "s1_data_table1_fruit_parameters.csv"
COMPARE = HERE / "compare.csv"
OUT = HERE / "overlays"

# Panel layout of Fig 2 (pixel coordinates of the 2220 x 1753 image).  For each panel: the S1 Data
# column, the crop box, two labelled x ticks (value, pixel x), two labelled y ticks (count, pixel y),
# and the bins (first edge, width, number of bars) read from the panel's axis labels.
PANELS = {
    "2a": dict(col="Weight/mg", crop=(0, 0, 1110, 870),
               xticks=((6.8, 164.5), (8.6, 898.5)),        # ticks labelled 6.8 and 8.6
               yticks=((25, 133.0), (5, 618.0)),           # ticks labelled 25 and 5
               bins=(6.8, 0.2, 9), units=100),             # values printed in hundredths
    "2b": dict(col="Length of long axis/mm", crop=(1120, 0, 2220, 870),
               xticks=((26.0, 1343.5), (28.0, 2043.0)),    # ticks labelled 26.0 and 28.0
               yticks=((25, 131.5), (5, 616.5)),
               bins=(25.8, 0.2, 11), units=10),
    "2c": dict(col="Length of minor axis/mm", crop=(0, 900, 1110, 1753),
               xticks=((22.2, 176.5), (23.8, 959.5)),      # ticks labelled 22.2 and 23.8
               yticks=((25, 1051.0), (5, 1536.0)),
               bins=(22.2, 0.2, 8), units=10),
    "2d": dict(col="Length of the stalk/mm", crop=(1120, 900, 2220, 1753),
               xticks=((30.0, 1354.5), (40.0, 2053.5)),    # ticks labelled 30.0 and 40.0
               yticks=((25, 1051.0), (5, 1536.0)),
               bins=(30.0, 1.0, 10), units=10),
}
TOL_COUNT = 0.25            # a bar "agrees" when its read height is within 0.25 count of the S1 count


def figure_image():
    doc = fitz.open(PDF)
    page = doc[PAGE]
    xref = page.get_images()[0][0]
    pix = fitz.Pixmap(doc, xref)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    return img[:, :, :3] if pix.n >= 3 else np.repeat(img, 3, axis=2)


def lin(p, q):
    """map from axis value to pixel through two ticks (value, pixel)"""
    (v1, p1), (v2, p2) = p, q
    s = (p2 - p1) / (v2 - v1)
    return lambda v: p1 + (np.asarray(v, float) - v1) * s, s


def read_bar_heights(gray, P):
    x_of, _ = lin(*P["xticks"])
    y_of, sy = lin(*P["yticks"])
    lo, w, k = P["bins"]
    y0 = float(y_of(0))
    heights = []
    for i in range(k):
        xa, xb = int(round(float(x_of(lo + i * w)))) + 8, int(round(float(x_of(lo + (i + 1) * w)))) - 8
        top = int(round(float(y_of(26.5))))   # below the fitted equation printed at the top
        found = None
        for row in range(top, int(y0) + 3):
            if (gray[row, xa:xb] < 120).mean() > 0.85:
                # centre of the dark edge (a few px thick)
                end = row
                while (gray[end + 1, xa:xb] < 120).mean() > 0.85:
                    end += 1
                found = (row + end) / 2
                break
        heights.append((y0 - found) / -sy if found is not None else float("nan"))
    return heights


def bin_counts(int_values, P):
    """histogram of values given in integer units (e.g. tenths), bins [lo, hi)"""
    lo, w, k = P["bins"]
    u = P["units"]
    lo_u, w_u = round(lo * u), round(w * u)
    idx = [(v - lo_u) // w_u for v in int_values]
    return [sum(1 for j in idx if j == i) for i in range(k)], sum(1 for j in idx if j < 0 or j >= k)


def main():
    ticks = "--ticks" in sys.argv
    img = figure_image()
    gray = img.mean(axis=2)
    data = list(csv.DictReader(open(DATA, encoding="utf-8")))
    comp = list(csv.DictReader(open(COMPARE, encoding="utf-8")))
    OUT.mkdir(exist_ok=True)
    table = []
    for name, P in PANELS.items():
        col, u = P["col"], P["units"]
        lo, w, k = P["bins"]
        pub = [round(float(r[col]) * u) for r in data]
        rep = [r[f"{col}_diff"] == "0" or abs(float(r[f"{col}_diff"])) < 0.5 / u for r in comp]
        all_c, outside = bin_counts(pub, P)
        rep_c, _ = bin_counts([v for v, ok in zip(pub, rep) if ok], P)
        oth_c, _ = bin_counts([v for v, ok in zip(pub, rep) if not ok], P)
        fig_h = read_bar_heights(gray, P)
        agree = 0
        for i in range(k):
            e1, e2 = lo + i * w, lo + (i + 1) * w
            ok = abs(fig_h[i] - all_c[i]) <= TOL_COUNT
            agree += ok
            table.append(dict(panel=f"Fig 2 ({name[-1]})", column=col, bin=f"[{e1:g}, {e2:g})",
                              figure_bar_height=f"{fig_h[i]:.2f}", s1_count=all_c[i],
                              s1_count_reproduced_cells=rep_c[i], s1_count_other_cells=oth_c[i],
                              agrees=int(ok)))
        print(f"Fig 2{name[-1]} {col}: {agree} of {k} bars equal the S1 Data count (±{TOL_COUNT}); "
              f"figure total {sum(round(h) for h in fig_h)}, S1 total {sum(all_c)} "
              f"({outside} S1 values outside the plotted bins)")

        # ---------------- the overlay image
        x_of, _ = lin(*P["xticks"])
        y_of, _ = lin(*P["yticks"])
        x0c, y0c, x1c, y1c = P["crop"]
        crop = img[y0c:y1c, x0c:x1c]
        fig, axes = plt.subplots(1, 2, figsize=(2 * (x1c - x0c) / 100, (y1c - y0c) / 100 + 0.9), dpi=100)
        for ax in axes:
            ax.imshow(crop, extent=(x0c, x1c, y1c, y0c), interpolation="lanczos")
            ax.set_xlim(x0c, x1c)
            ax.set_ylim(y1c, y0c)
            ax.axis("off")
        axes[0].set_title("Fig 2 as published", fontsize=15)
        ax = axes[1]
        for i in range(k):
            xa, xb = float(x_of(lo + i * w)), float(x_of(lo + (i + 1) * w))
            yb, ym, yt = float(y_of(0)), float(y_of(rep_c[i])), float(y_of(all_c[i]))
            if rep_c[i]:
                ax.add_patch(plt.Rectangle((xa + 4, ym), xb - xa - 8, yb - ym, fill=False,
                                           ec="red", lw=2.6))
            if oth_c[i]:
                ax.add_patch(plt.Rectangle((xa + 4, yt), xb - xa - 8, ym - yt, fill=False,
                                           ec="blue", lw=2.6))
            ax.text((xa + xb) / 2, yt - 6, str(all_c[i]), color="blue" if oth_c[i] else "red",
                    ha="center", va="bottom", fontsize=11, fontweight="bold")
        if ticks:
            for v, px in P["xticks"]:
                ax.plot([px, px], [float(y_of(0)), float(y_of(0)) + 25], color="lime", lw=2)
            for v, py in P["yticks"]:
                xl = float(x_of(lo)) - 60
                ax.plot([xl, xl + 40], [py, py], color="lime", lw=2)
        ax.plot([], [], color="red", lw=2.6, label="S1 Data: fruits reproduced by replay.py")
        ax.plot([], [], color="blue", lw=2.6, label="S1 Data: other fruits (stacked above)")
        ax.legend(loc="upper right", fontsize=10, framealpha=0.95)
        ax.set_title(f"Fig 2{name[-1]}: {agree} of {k} bars equal the S1 Data histogram "
                     f"(±{TOL_COUNT} count)\n{sum(rep)} of 100 fruits reproduced by MATLAB rng(0); randn",
                     fontsize=13)
        fig.tight_layout()
        fig.savefig(OUT / f"figure_{name}_overlay.png", dpi=100)
        plt.close(fig)

    with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as fh:
        wtr = csv.DictWriter(fh, fieldnames=list(table[0]))
        wtr.writeheader()
        wtr.writerows(table)


if __name__ == "__main__":
    main()
