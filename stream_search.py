"""Search the first N draws of the default stream for a run of published cells.

    python stream_search.py "sfig1 c" C 12 107 4000000

Assumes each cell is a + b * u, with a and b round (at most 3 decimals), consecutive rows taking
consecutive draws, and any number of the cells shifted by a round constant. For every start position
it takes each pair of neighbouring rows, solves for (a, b), and counts the pairs whose a and b are both
within the cells' rounding error of a multiple of 0.001. A run drawn from the stream gives many such
pairs at its true start position and about none elsewhere, even when 40% of its cells are shifted.
A position with at least 2 such pairs is then checked by counting the rows that equal a + b * u to the
cells' rounding error. Prints the best positions ("no hits" if none has at least 5 such rows).
The row range must be all numeric. Standard NumPy only.
"""
import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

HERE = Path(__file__).resolve().parent


def decimals(text):
    mant = text.lower().split("e")[0]
    return len(mant.split(".")[1]) if "." in mant else 0


def search(x, prec, u, chunk=200000, need_pairs=2, need_rows=5):
    n = len(x)
    dx = x[1:] - x[:-1]
    tol_b = 40 * prec * 1000          # |du| > 0.05 bounds the error of b by 20 * prec / 0.05 ... in units of 0.001
    tol_a = 41 * prec * 1000
    hits = []
    for s in range(0, len(u) - n, chunk):
        win = sliding_window_view(u[s:s + chunk + n], n)[:chunk]
        du = win[:, 1:] - win[:, :-1]
        with np.errstate(all="ignore"):
            b = dx[None, :] / du
            a = x[None, :-1] - b * win[:, :-1]
        good = (np.abs(du) > 0.05) & (np.abs(b) > 0.002)
        good &= np.abs(b * 1000 - np.round(b * 1000)) < tol_b
        good &= np.abs(a * 1000 - np.round(a * 1000)) < tol_a
        for i in np.where(good.sum(1) >= need_pairs)[0]:
            uu = win[i]
            pairs = Counter((round(float(a[i, j]), 3), round(float(b[i, j]), 3)) for j in np.where(good[i])[0])
            (aa, bb), _ = pairs.most_common(1)[0]
            rows = int((np.abs(aa + bb * uu - x) <= 1.2 * prec).sum())
            if rows >= need_rows:
                hits.append((rows, s + int(i), aa, bb))
    return sorted(hits, reverse=True)


def main():
    sheet, col, r0, r1, n_draws = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    vals, dec = {}, 0
    with open(HERE / "source_data.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["sheet"] == sheet and r["cell"].rstrip("0123456789") == col and r0 <= int(r["row"]) <= r1:
                vals[int(r["row"])] = float(r["value"])
                dec = max(dec, decimals(r["value"]))
    x = np.array([vals.get(r, np.nan) for r in range(r0, r1 + 1)])
    if np.isnan(x).any():
        raise SystemExit("rows %d-%d are not all numeric" % (r0, r1))
    dec = min(dec, 12)
    prec = 0.5 * 10.0 ** -dec
    u = np.random.RandomState(5489).random_sample(n_draws)
    hits = search(x, prec, u)
    label = f"{sheet} {col} rows {r0}-{r1} ({len(x)} cells, {dec} decimals), first {n_draws} draws:"
    print(label, "; ".join(f"start {p}: {rows} cells = {a:g} + {b:g} u" for rows, p, a, b in hits[:3]) if hits else "no hits")


if __name__ == "__main__":
    main()
