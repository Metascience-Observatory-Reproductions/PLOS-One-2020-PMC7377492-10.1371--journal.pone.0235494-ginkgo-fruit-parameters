"""Print the README's tables from compare.csv (written by replay.py).  Run:  python readme_tables.py"""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
COLS = [("Weight/mg", 2), ("Length of the stalk/mm", 1), ("Length of long axis/mm", 1),
        ("Length of minor axis/mm", 1)]

print("<table>")
print("<tr><th rowspan=\"2\">Number</th>" + "".join(f"<th colspan=\"2\">{c}</th>" for c, _ in COLS) + "</tr>")
print("<tr>" + "<th>published</th><th>generated</th>" * len(COLS) + "</tr>")
show = list(range(0, 6)) + [None] + list(range(94, 100))
for i in show:
    if i is None:
        print("<tr><td colspan=\"9\">fruits 7-94: see <code>compare.csv</code></td></tr>")
        continue
    r = rows[i]
    cells = []
    for c, d in COLS:
        p, g = r[f"{c}_published"], f"{float(r[f'{c}_generated']):.{d}f}"
        cells.append(f"<td>{p}</td><td>{g if g == p else '<b>' + g + '</b>'}</td>")
    print(f"<tr><td>{r['Number']}</td>" + "".join(cells) + "</tr>")
print("</table>")

print("\nCells that do not reproduce (published / generated, rounded as printed):\n")
for c, d in COLS:
    bad = []
    for r in rows:
        p, g = r[f"{c}_published"], f"{float(r[f'{c}_generated']):.{d}f}"
        if p != g:
            bad.append(f"{r['Number']}: {p} / {g}")
    print(f"- `{c}` ({len(bad)}): " + "; ".join(bad))
