"""Regenerate the Source Data cells of Zhou et al. 2022 (Nat Commun 13:6014) from one random stream.

Needs NumPy only. Reads source_data.csv (the published cells) and recipe.csv (which cells come from
which stream positions), writes compare.csv, and exits non-zero if any claimed cell fails.

Stream: np.random.RandomState(5489).random_sample(), i.e. the first 50,000 draws of MATLAB's
default generator (rng('default'); rand). Position k is the (k+1)-th draw, u[k] in Python.

Recipe kinds (recipe.csv):
  block           published = a + b * u[stream_first + (row - row_first)]        rows row_first..row_last
  offset          published = a + b * u[stream_first] + delta                    one cell
  derived         published = 1 - (sum of the source columns of the same row)    rows row_first..row_last
  derived_offset  published = 1 - (sum of the source columns) + delta            one cell
Only `block` and `derived` cells are counted as reproduced. `offset` and `derived_offset` cells are
the ones whose published value differs from the generated value by a round constant.
"""
import csv
import math
import sys
from collections import Counter, OrderedDict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SEED = 5489
N_DRAWS = 50000
DEC6_SHEETS = {"fig1 j", "sfig1 d"}   # these sheets print every value to 6 decimals; the others to 15 significant digits


def fmt_diff(d):
    return "0" if d == 0 else f"{d:.2e}"


def same(sheet, published, generated):
    """published equals generated at the precision the sheet prints: within half a unit of the 6th
    decimal, or within one unit of the 15th significant digit (Excel keeps 15 digits; the last one can
    differ by one from the exact generator output)."""
    if sheet in DEC6_SHEETS:
        return abs(published - generated) <= 0.5e-6 * (1 + 1e-9)
    if generated == 0:
        return published == 0
    unit = 10.0 ** (math.floor(math.log10(abs(generated))) - 14)
    return abs(published - generated) < unit * (1 + 1e-9)


def same_shifted(sheet, published, generated):
    """as same(), or equal to 15 decimal places (hand-entered values such as 0.095595137556125)."""
    return same(sheet, published, generated) or abs(published - generated) <= 1e-15


def derived_value(mode, sources):
    if mode == "r9":                         # 1 - round(x, 9) - round(y, 9), printed to 9 decimals
        sources = [round(s, 9) for s in sources]
    return 1.0 - sum(sources)


def derived_same(mode, published, generated):
    if mode == "sig":
        return abs(published - generated) <= 1e-15
    if mode == "r9":
        return abs(published - generated) <= 1e-12
    return abs(published - generated) <= 0.5e-6 * (1 + 1e-9)


def main():
    u = np.random.RandomState(SEED).random_sample(N_DRAWS)

    cells = OrderedDict()   # (sheet, column, row) -> dict(cell, group, label, published)
    with open(HERE / "source_data.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            cells[(r["sheet"], r["cell"].rstrip("0123456789"), int(r["row"]))] = dict(
                cell=r["cell"], group=r["group"], label=r["column"], published=float(r["value"]))

    out = {}   # key -> (kind, stream position or "", generated, note)
    tally = Counter()
    failed = Counter()
    failures = []

    def put(key, kind, pos, gen, note, ok):
        out[key] = (kind, pos, gen, note)
        tally[kind] += 1
        if not ok:
            failed[kind] += 1
            failures.append((kind, key, cells[key]["published"], gen))

    with open(HERE / "recipe.csv", newline="", encoding="utf-8") as f:
        recipe = list(csv.DictReader(f))

    for r in recipe:
        sheet, col, kind = r["sheet"], r["column"], r["kind"]
        r0, r1 = int(r["row_first"]), int(r["row_last"])
        if kind in ("block", "offset"):
            a, b, p0 = float(r["a"]), float(r["b"]), int(r["stream_first"])
            delta = float(r["delta"]) if r["delta"] else 0.0
            for row in range(r0, r1 + 1):
                key = (sheet, col, row)
                pos = p0 + (row - r0)
                gen = a + b * float(u[pos])
                pub = cells[key]["published"]
                note = f"published = generated {delta:+g}" if kind == "offset" else ""
                put(key, kind, pos, gen, note,
                    same(sheet, pub, gen) if kind == "block" else same_shifted(sheet, pub, gen + delta))
        else:
            sources = r["sources"].split(";")
            mode = r["mode"]
            delta = float(r["delta"]) if r["delta"] else 0.0
            for row in range(r0, r1 + 1):
                key = (sheet, col, row)
                gen = derived_value(mode, [cells[(sheet, s, row)]["published"] for s in sources])
                pub = cells[key]["published"]
                note = f"1 - {' - '.join(sources)}" + (f"; published = formula {delta:+g}" if kind == "derived_offset" else "")
                put(key, kind, "", gen, note, derived_same(mode, pub, gen + delta))

    # ---- compare.csv: every numeric cell of the seven sheets
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["sheet", "cell", "row", "group", "column", "kind", "stream_position",
                    "published", "generated", "diff", "note"])
        for key, c in cells.items():
            if key in out:
                kind, pos, gen, note = out[key]
                w.writerow([key[0], c["cell"], key[2], c["group"], c["label"], kind, pos,
                            repr(c["published"]), repr(gen), fmt_diff(c["published"] - gen), note])
            else:
                w.writerow([key[0], c["cell"], key[2], c["group"], c["label"], "not reproduced", "",
                            repr(c["published"]), "", "", ""])

    # ---- summary
    sheets = list(OrderedDict.fromkeys(k[0] for k in cells))
    print(f"{'sheet':9s} {'generated':>14s} {'derived':>14s} {'shifted':>9s} {'not reproduced':>15s}")
    for s in sheets:
        cnt = Counter(out[k][0] for k in out if k[0] == s)
        bad = Counter(kk for (kk, key, _, _) in failures if key[0] == s)
        nr = sum(1 for k in cells if k[0] == s and k not in out)
        gen_n, der_n = cnt["block"], cnt["derived"]
        shifted = cnt["offset"] + cnt["derived_offset"]
        print(f"{s:9s} {gen_n - bad['block']:6d} of {gen_n:5d} {der_n - bad['derived']:6d} of {der_n:5d} {shifted:9d} {nr:15d}")
    n_gen, n_der = tally["block"], tally["derived"]
    n_shift = tally["offset"] + tally["derived_offset"]
    n_not = sum(1 for k in cells if k not in out)
    ok_gen, ok_der = n_gen - failed["block"], n_der - failed["derived"]
    ok_shift = n_shift - failed["offset"] - failed["derived_offset"]
    for kind, key, pub, gen in failures[:20]:
        print(f"MISMATCH {kind} {key} published {pub!r} generated {gen!r}")
    print(f"{ok_shift} of {n_shift} shifted cells equal the generated (or derived) value plus the listed constant; "
          f"they are not counted as reproduced.")
    print(f"{n_not} of {len(cells)} numeric cells in these sheets are not reproduced (listed in compare.csv).")
    print(f"{ok_gen} of {n_gen} generated cells reproduced at the printed precision (6 decimals, or 15 significant digits with the last digit within one unit) "
          f"and {ok_der} of {n_der} derived cells reproduced.")
    total, ok_total = n_gen + n_der, ok_gen + ok_der
    print(f"{ok_total} of {total} claimed cells reproduced.")
    return 0 if (ok_total == total and ok_shift == n_shift) else 1


if __name__ == "__main__":
    sys.exit(main())
