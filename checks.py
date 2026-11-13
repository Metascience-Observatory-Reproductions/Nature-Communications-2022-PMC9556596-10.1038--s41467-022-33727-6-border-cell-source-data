"""Consistency checks on the Source Data cells that need no random generator.

Reads source_data.csv (the published cells), recipe.csv and compare.csv (written by replay.py; run
`python replay.py` first if you changed anything). Standard library, plus SciPy for check 7.
"""
import csv
import math
from collections import Counter, OrderedDict, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEC6 = {"fig1 j", "sfig1 d"}

cells = OrderedDict()
with open(HERE / "source_data.csv", newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        cells[(r["sheet"], r["cell"].rstrip("0123456789"), int(r["row"]))] = dict(
            group=r["group"], label=r["column"], text=r["value"], value=float(r["value"]))
kind = {}
with open(HERE / "compare.csv", newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        kind[(r["sheet"], r["cell"].rstrip("0123456789"), int(r["row"]))] = r["kind"]
with open(HERE / "recipe.csv", newline="", encoding="utf-8") as f:
    recipe = list(csv.DictReader(f))
blocks = [r for r in recipe if r["kind"] == "block"]
columns = OrderedDict()
for (s, c, row), v in cells.items():
    columns.setdefault((s, c), (v["group"], v["label"]))


def name(s, c):
    g, l = columns[(s, c)]
    return f"{s} {c} ({g + ' ' if g else ''}{l})"


def sig_digits(text):
    digits = text.lower().split("e")[0].replace("-", "").replace(".", "").lstrip("0")
    return len(digits.rstrip("0")) if "." in text else len(digits)


def rows_of(s, c):
    return sorted(r for (ss, cc, r) in cells if ss == s and cc == c)


# ---------------------------------------------------------------------------------------------
print("1. Number of values per column against the n printed on the panels of Fig. 1")
# n labels read off the published figure (Nature Communications 13:6014, Fig. 1, page 3 of the PDF)
panel_n = {("fig1 c", "C"): 102, ("fig1 c", "D"): 105, ("fig1 c", "E"): 103,
           ("fig1 e", "E"): 93, ("fig1 e", "F"): 102, ("fig1 e", "G"): 105,
           ("fig1 e", "I"): 93, ("fig1 e", "J"): 102, ("fig1 e", "K"): 105,
           ("fig1 e", "M"): 93, ("fig1 e", "N"): 102, ("fig1 e", "O"): 105,
           ("fig1 g", "B"): 102, ("fig1 g", "C"): 102, ("fig1 g", "D"): 102,
           ("fig1 g", "F"): 97, ("fig1 g", "G"): 97, ("fig1 g", "H"): 97,
           ("fig1 j", "B"): 56, ("fig1 j", "C"): 56, ("fig1 j", "E"): 60, ("fig1 j", "F"): 60,
           ("fig1 j", "H"): 59, ("fig1 j", "I"): 59}
agree = 0
for (s, c), n in panel_n.items():
    got = len(rows_of(s, c))
    agree += got == n
    if got != n:
        print(f"   DIFFERENT {name(s, c)}: {got} values, panel prints n = {n}")
gen_in_panels = sum(1 for (s, c, r), k in kind.items() if (s, c) in panel_n and k != "not reproduced")
all_in_panels = sum(1 for (s, c, r) in cells if (s, c) in panel_n)
print(f"   {agree} of {len(panel_n)} columns have exactly the number of values printed on their panel.")
print(f"   Of the {all_in_panels} values in these columns, {gen_in_panels} are reproduced (generated, derived or shifted),")
print(f"   so the counted n includes the reproduced cells.")

# ---------------------------------------------------------------------------------------------
print("\n2. Printed digits: where each column switches from short numbers to 15-digit numbers")
print("   (sheets that print 15 significant digits; the other two sheets print every cell to 6 decimals;")
print("   zeros are ignored; 'reproduced' says whether the column has reproduced cells)")
print(f"   {'column':40s} {'rows <=9 digits':>16s} {'first row >=12 digits':>22s} {'cells >=12 digits':>18s}  reproduced")
for (s, c), (g, l) in columns.items():
    if s in DEC6:
        continue
    rs = [r for r in rows_of(s, c) if cells[(s, c, r)]["value"] != 0]
    long_rows = [r for r in rs if sig_digits(cells[(s, c, r)]["text"]) >= 12]
    if not long_rows:
        continue
    first = min(long_rows)
    before = [r for r in rs if r < first]
    n_rep = sum(1 for r in rs if kind[(s, c, r)] != "not reproduced")
    print(f"   {name(s, c):40s} {('rows %d-%d' % (min(before), max(before))) if before else '-':>16s} "
          f"{first:>22d} {len(long_rows):>10d} of {len(rs) - len(before):<3d}  {'yes' if n_rep else 'no'}")

# ---------------------------------------------------------------------------------------------
print("\n3. Components that sum to 1")
groups = [("fig1 e", "EIM"), ("fig1 e", "FJN"), ("fig1 e", "GKO"), ("fig1 g", "BCD"), ("fig1 g", "FGH"),
          ("fig1 j", "BC"), ("fig1 j", "EF"), ("fig1 j", "HI"),
          ("sfig1 d", "DEF"), ("sfig1 d", "HIJ"), ("sfig1 d", "LMN")]
for s, cols in groups:
    rs = [r for r in rows_of(s, cols[0]) if all((s, c, r) in cells for c in cols)]
    dev = [abs(sum(cells[(s, c, r)]["value"] for c in cols) - 1) for r in rs]
    tol = 1e-6 if s in DEC6 else 1e-8
    print(f"   {s} {'+'.join(cols):4s}: {sum(d < tol for d in dev):3d} of {len(rs):3d} rows sum to 1 "
          f"(largest deviation {max(dev):.1e}); {'headers ' + ' / '.join(columns[(s, c)][1] for c in cols)}")

# ---------------------------------------------------------------------------------------------
print("\n4. Cells that equal the generated value plus a round constant")
rng = {}
for r in blocks:
    a, b = float(r["a"]), float(r["b"])
    rng[(r["sheet"], r["column"])] = rng.get((r["sheet"], r["column"]), []) + [(min(a, a + b), max(a, a + b))]
shift = [r for r in recipe if r["kind"] in ("offset", "derived_offset")]
by_sheet = defaultdict(list)
for r in shift:
    by_sheet[r["sheet"]].append(r)
outside = 0
for r in shift:
    if r["kind"] != "offset":
        continue
    pub = cells[(r["sheet"], r["column"], int(r["row_first"]))]["value"]
    a, b = float(r["a"]), float(r["b"])
    lo, hi = min(a, a + b), max(a, a + b)
    outside += not (lo - 1e-9 <= pub <= hi + 1e-9)
n_off = sum(1 for r in shift if r["kind"] == "offset")
print(f"   {len(shift)} cells in all ({n_off} in generated columns, {len(shift) - n_off} in derived columns); "
      f"each equals its generated (or derived) value plus a constant with at most 3 decimals.")
print(f"   {outside} of the {n_off} shifted generated cells lie outside the range [a+b, a] of the draw they were shifted from;")
print(f"   {n_off - outside} stay inside it.")
for s, rr in by_sheet.items():
    deltas = Counter(float(r["delta"]) for r in rr)
    print(f"   {s:8s} {len(rr):3d} cells; constants (count): "
          + ", ".join(f"{d:+g} ({n})" if n > 1 else f"{d:+g}" for d, n in sorted(deltas.items())))

# ---------------------------------------------------------------------------------------------
print("\n5. The stream positions the blocks use")
spans = []
for r in recipe:
    if r["kind"] in ("block", "offset"):
        n = int(r["row_last"]) - int(r["row_first"]) + 1
        spans.append((int(r["stream_first"]), int(r["stream_first"]) + n - 1, r["sheet"], r["column"]))
spans.sort()
used = sum(b - a + 1 for a, b, _, _ in spans)
overlap = any(spans[i][1] >= spans[i + 1][0] for i in range(len(spans) - 1))
print(f"   {len(spans)} stream segments, {used} positions used, from {spans[0][0]} to {spans[-1][1]}; "
      f"{'positions overlap' if overlap else 'no position is used twice'}.")
runs = []
for a, b, s, c in spans:
    if runs and a == runs[-1][1] + 1:
        runs[-1][1] = b
        if (s, c) not in runs[-1][2]:
            runs[-1][2].append((s, c))
    else:
        runs.append([a, b, [(s, c)]])
print(f"   {len(runs)} runs of consecutive positions (longest {max(b - a + 1 for a, b, _ in runs)}):")
for a, b, cs in runs:
    if b - a + 1 >= 60:
        print(f"      {a:6d}-{b:6d}  " + ", ".join(f"{s} {c}" for s, c in cs))

# ---------------------------------------------------------------------------------------------
print("\n6. Ranges of the draws (a and a + b have at most 3 decimals)")
nice = all(abs(float(r[k]) * 1000 - round(float(r[k]) * 1000)) < 1e-6
           for r in blocks for k in ("a",)) and \
    all(abs((float(r["a"]) + float(r["b"])) * 1000 - round((float(r["a"]) + float(r["b"])) * 1000)) < 1e-6 for r in blocks)
print(f"   all {len(blocks)} blocks: {'yes' if nice else 'NO'}")
by_col = defaultdict(list)
for r in blocks:
    a, b = float(r["a"]), float(r["b"])
    by_col[(r["sheet"], r["column"])].append((int(r["row_first"]), int(r["row_last"]), min(a, a + b), max(a, a + b)))
for (s, c), bl in by_col.items():
    ranges = []
    for r0, r1, lo, hi in sorted(bl):
        t = f"[{lo:g}, {hi:g}]"
        if not ranges or ranges[-1][0] != t:
            ranges.append([t, r0, r1])
        else:
            ranges[-1][2] = r1
    print(f"   {name(s, c):38s} " + "; ".join(f"rows {a}-{b}: {t}" for t, a, b in ranges))

# ---------------------------------------------------------------------------------------------
print("\n7. The Mann-Whitney P values of Supplementary Note 1 recomputed from all cells of the column")
# Supplementary Note 1 of the paper (Supplementary Information PDF, "Figure 1. e", "Figure 1. g", "Figure 1. j")
# lists these P values; "<0.0001" is how it prints the small ones. Two-sided test; SciPy's default method.
from scipy.stats import mannwhitneyu


def values(s, c):
    return [cells[(s, c, r)]["value"] for r in rows_of(s, c)]


listed = {  # (sheet, columns of the three groups): {comparison index pair: [printed P for each of the panels]}
    "Fig 1 e contacts":    ("fig1 e", "EFG", [("balanced vs loose", 0, 1, "0.04"), ("loose vs tight", 1, 2, "0.0476"), ("balanced vs tight", 0, 2, "0.9487")]),
    "Fig 1 e cables":      ("fig1 e", "IJK", [("balanced vs loose", 0, 1, "<0.0001"), ("loose vs tight", 1, 2, "<0.0001"), ("balanced vs tight", 0, 2, "<0.0001")]),
    "Fig 1 e protrusions": ("fig1 e", "MNO", [("balanced vs loose", 0, 1, "<0.0001"), ("loose vs tight", 1, 2, "<0.0001"), ("balanced vs tight", 0, 2, "<0.0001")]),
    "Fig 1 c":             ("fig1 c", "CDE", [("balanced vs loose", 0, 1, "<0.0001"), ("loose vs tight", 1, 2, "<0.0001"), ("balanced vs tight", 0, 2, "<0.0001")]),
    "Fig 1 g cables":      ("fig1 g", "BCD", [("front vs middle", 0, 1, "<0.0001"), ("front vs rear", 0, 2, "<0.0001"), ("middle vs rear", 1, 2, "<0.0001")]),
    "Fig 1 g protrusions": ("fig1 g", "FGH", [("front vs middle", 0, 1, "<0.0001"), ("front vs rear", 0, 2, "<0.0001"), ("middle vs rear", 1, 2, "0.0012")]),
    "Fig 1 j cables":      ("fig1 j", "BEH", [("balanced vs loose", 0, 1, "<0.0001"), ("loose vs tight", 1, 2, "<0.0001"), ("balanced vs tight", 0, 2, "<0.0001")]),
    "Fig 1 j protrusions": ("fig1 j", "CFI", [("balanced vs loose", 0, 1, "<0.0001"), ("loose vs tight", 1, 2, "<0.0001"), ("balanced vs tight", 0, 2, "<0.0001")]),
}
n_agree = n_all = 0
for panel, (sheet, cols, comps) in listed.items():
    groups = [values(sheet, c) for c in cols]
    for label, i, j, printed in comps:
        p = mannwhitneyu(groups[i], groups[j], alternative="two-sided").pvalue
        ok = p < 1e-4 if printed.startswith("<") else abs(p - float(printed)) < 0.5e-4 * (1 if len(printed) > 4 else 100)
        n_all += 1
        n_agree += ok
        print(f"   {panel:20s} {label:18s} n = {len(groups[i])}, {len(groups[j])}  recomputed P = {p:.4g}   printed {printed:8s} {'agrees' if ok else 'DIFFERS'}")
print(f"   {n_agree} of {n_all} printed P values agree with the recomputation from the published cells.")

# ---------------------------------------------------------------------------------------------
print("\n8. The group definitions in the Results text against the cable-discontinuity cells (Fig. 1c)")
# Results: tight "cable discontinuity <=8%"; loose ">=25%"; balanced "8% < cable discontinuity < 25%".
checks8 = [("tight", "E", lambda v: v <= 0.08), ("loose", "D", lambda v: v >= 0.25), ("balanced", "C", lambda v: 0.08 < v < 0.25)]
for label, c, test in checks8:
    v = values("fig1 c", c)
    print(f"   {label:9s} {sum(test(x) for x in v)} of {len(v)} cells within the stated range; "
          f"min {min(v):.4f}, max {max(v):.4f}; {sum(1 for r in rows_of('fig1 c', c) if kind[('fig1 c', c, r)] != 'not reproduced')} of them reproduced or shifted")

# ---------------------------------------------------------------------------------------------
print("\n9. How exactly the generated cells equal the printed digits")
# replay.py accepts a generated cell when it is within one unit of the 15th significant digit (or within half
# a unit of the 6th decimal on fig1 j and sfig1 d). This counts the cells that equal the correctly rounded
# generator output exactly, and those that differ from it in the 15th digit.
exact = off = 0
worst = 0.0
with open(HERE / "compare.csv", newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["kind"] != "block":
            continue
        g, p = float(r["generated"]), float(r["published"])
        want = float(f"{g:.6f}") if r["sheet"] in DEC6 else float(f"{g:.15g}")
        if want == p:
            exact += 1
        else:
            off += 1
            worst = max(worst, abs(p - g) / 10.0 ** (math.floor(math.log10(abs(g))) - 14))
print(f"   {exact} of {exact + off} generated cells equal the generator output rounded to the printed digits;")
print(f"   {off} cells (all in the 15-digit sheets) differ from the rounded output in the 15th digit by at most {worst:.2f} of its unit")
print(f"   (an absolute difference of about 1e-15 or less).")
