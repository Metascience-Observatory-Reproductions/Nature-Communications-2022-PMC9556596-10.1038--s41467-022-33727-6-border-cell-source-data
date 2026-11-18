# Reproducing data in "Two Rac1 pools integrate the direction and coordination of collective cell migration" with a random number generator

**Summary**

- 2,685 numeric cells of the paper's Source Data workbook (7 sheets: Fig. 1c, 1e, 1g, 1j; Supplementary Fig. 1c, 1d, 1f) are reproduced: 1,832 as `a + b * u` from MATLAB's default random stream (seed 5489), and 853 as `1 - (other columns of the same row)`.
- Each run of rows takes consecutive draws with round `a` and `b` (at most 3 decimals); 1,901 positions of the first 48,000 draws are used, none twice. The cells match the printed 6 decimals or 15 significant digits.
- The paper presents the workbook as the source data of box plots of border-cell measurements. It does not say that any value was simulated.
- In the same columns, the top rows hold short numbers that do not reproduce, and 80 cells equal a generated value plus a round constant. 803 of the 3,568 numeric cells in these sheets are not reproduced.

## Paper

Zhou S., Li P., Liu J., Liao J., Li H., Chen L., Li Z., Guo Q., Belguise K., Yi B., Wang X. "Two Rac1 pools integrate the direction and coordination of collective cell migration." *Nature Communications* 2022; 13: 6014 (published 12 October 2022). [doi:10.1038/s41467-022-33727-6](https://doi.org/10.1038/s41467-022-33727-6) · [Europe PMC](https://europepmc.org/article/PMC/PMC9556596).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The Source Data workbook (`41467_2022_33727_MOESM13_ESM.xlsx`) has one sheet per figure panel. The Fig. 1 panels compare border cell groups classed as "balanced", "loose" or "tight": 1c cable discontinuity, 1e relative F-actin intensity at contacts, cables and protrusions, 1g front/middle/rear distribution of F-actin, 1j relative number of actin flows. Supplementary Fig. 1c, 1d and 1f show cell area, peripheral F-actin by position, and Myosin-II at cables. What the paper says:

- Legend of Fig. 1: "Boxplot shows medians, 25th and 75th percentiles as box limits, minimum and maximum values as whiskers; each datapoint is displayed as a dot (from n biologically independent samples for each border cell group)". It adds "Source data are provided as a Source Data file."
- Methods ("Measurement of migration speed, protrusion number, cable discontinuity and border cell area"): "Cable discontinuity was calculated from the length ratio between the total broken cable sections and the total region (including all cables and broken cable sections) of border cell groups."
- Data availability: "Complete data are available in the main article, supplementary materials, and source data files."

`source_data.csv` holds every numeric cell of the seven sheets (3,568 cells), transcribed from the workbook with its cell address.

## Finding

The workbook was read with this recipe (MATLAB, which the Methods name for the authors' analysis code):

```matlab
rng('default');                 % Mersenne Twister, seed 5489
u = rand(50000, 1);             % position k is u(k+1)
% a block of n consecutive rows of one column:
x = a + b * u(start+1 : start+n);              % a, b round, e.g. 0.38 + 0.08*u
% a column that completes a row to 1:
z = 1 - x - y;                                 % e.g. protrusion = 1 - contact - cable
```

- **Generated columns: 1,832 cells in 105 blocks.** Each block is a run of rows of one column, all drawn from `a + b * u` with `a` and `a + b` having at most 3 decimals (for example `0.38 + 0.08*u`, so cables of loose groups lie in [0.38, 0.46]).
- **Derived columns: 853 cells.** One column of each triplet of proportions is `1 - the other two` of the same row, from the printed values. Fig. 1j and Supplementary Fig. 1d are printed to 6 decimals, the other sheets to 15 significant digits.
- **Stream positions.** Blocks of one column continue each other (fig1 e: cables of loose groups take draws 0-91, cables of balanced groups 92-174). Different columns and sheets use other stretches of the same stream, up to position 47,999. The stretches are not in the order of the sheets (see "Not explained").
- The paper does not say the values were simulated.
- `python replay.py` writes `compare.csv` and ends with `2685 of 2685 claimed cells reproduced.`

### Reproduced cells by sheet

| sheet | panel | generated | derived | generated + constant | not reproduced |
|---|---|---|---|---|---|
| fig1 c | cable discontinuity | 89 | 0 | 3 | 218 |
| fig1 e | F-actin intensity | 534 | 269 | 5 | 92 |
| fig1 g | F-actin by position | 361 | 179 | 0 | 57 |
| fig1 j | actin flows | 145 | 152 | 7 | 46 |
| sfig1 c | cell area | 73 | 0 | 24 | 219 |
| sfig1 d | peripheral F-actin by position | 518 | 253 | 41 | 103 |
| sfig1 f | Myosin-II | 112 | 0 | 0 | 68 |
| total | | 1,832 | 853 | 80 | 803 |

## Published vs generated values

Selected rows of `compare.csv`; generated values are shown at the printed precision (`compare.csv` has them in full, with the difference). 

<table>
<tr><th rowspan="2">Sheet, cell</th><th rowspan="2">Column</th><th rowspan="2">Stream position</th><th colspan="2">Value</th><th rowspan="2">Relation</th></tr>
<tr><th>Published</th><th>Generated (as printed)</th></tr>
<tr><td>fig1 e J20</td><td>cables loose</td><td>0</td><td>0.445177894911454</td><td>0.445177894911454</td><td>draw</td></tr>
<tr><td>fig1 e J22</td><td>cables loose</td><td>2</td><td>0.390158945303481</td><td>0.39015894530348</td><td>draw</td></tr>
<tr><td>fig1 e I20</td><td>cables balanced</td><td>92</td><td>0.646920244699103</td><td>0.646920244699103</td><td>draw</td></tr>
<tr><td>fig1 e K20</td><td>cables tight</td><td>none</td><td>0.874543737</td><td>0.874543737</td><td>1 - other columns</td></tr>
<tr><td>fig1 c C12</td><td>balanced</td><td>4634</td><td>0.1437529807001</td><td>0.1437529807001</td><td>draw</td></tr>
<tr><td>fig1 c C57</td><td>balanced</td><td>4679</td><td>0.169092708755219</td><td>0.169092708755219</td><td>draw</td></tr>
<tr><td>fig1 c C58</td><td>balanced</td><td>4680</td><td>0.232394902588</td><td>0.132394902588</td><td>draw +0.1</td></tr>
<tr><td>fig1 g B14</td><td>cable front</td><td>2495</td><td>0.178197108841017</td><td>0.178197108841017</td><td>draw</td></tr>
<tr><td>fig1 g D14</td><td>cable rear</td><td>none</td><td>0.426840469285262</td><td>0.426840469285262</td><td>1 - other columns</td></tr>
<tr><td>sfig1 c E13</td><td>tight</td><td>5594</td><td>421.324763983323</td><td>421.324763983323</td><td>draw</td></tr>
<tr><td>sfig1 d D17</td><td>balanced front</td><td>1268</td><td>0.369779</td><td>0.369779</td><td>draw</td></tr>
<tr><td>sfig1 d F17</td><td>balanced rear</td><td>none</td><td>0.369812</td><td>0.369812</td><td>1 - other columns</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Counts.** All 24 columns checked have exactly the n printed on their Fig. 1 panel; of their 2,157 values, 1,744 are reproduced or shifted.
2. **Short numbers at the top of columns.** On the 15-digit sheets the first rows of a column (rows 10-19 of fig1 e, for example) have 9 significant digits or fewer; from row 20 every cell has 12 or more. 262 short cells are not reproduced, and the 94 short cells that are reproduced are derived (1 - other columns).
3. **Components sum to 1.** Contact + cable + protrusion sum to 1 in 93, 102 and 105 rows of fig1 e, and so do the front/middle/rear columns of fig1 g and sfig1 d (sfig1 d H+I+J: 94 of 101 rows, L+M+N: 99 of 103; the other rows hold shifted derived cells).
4. **Shifted cells.** 80 cells equal a generated (or derived) value plus a round constant of at most 3 decimals, for example +0.1 on fig1 c C58 (table above). 16 of the 69 shifted generated cells lie outside the range of their block.
5. **Stream positions.** 174 segments, 1,901 positions, none used twice; 28 runs of consecutive positions, the longest 270 (fig1 e F, E, G: 19,710-19,979). In all 105 blocks `a` and `a + b` have at most 3 decimals.
6. **P values.** Recomputed Mann-Whitney P values (two-sided, SciPy) agree with Supplementary Note 1 in 20 of 24 comparisons, Fig. 1e contacts differ: balanced vs loose printed 0.04, recomputed 3.0e-12; loose vs tight 0.0476 vs 3.1e-18; balanced vs tight 0.9487 vs 0.24. Fig. 1g protrusions middle vs rear: 0.0012 vs 0.0013.
7. **Group definitions.** The Results define tight groups as "cable discontinuity ≤8%", loose groups as "≥25%" and balanced groups as "8% <cable discontinuity < 25%". All cells of the three fig1 c columns (103, 105, 102) lie in those ranges. None of the loose or tight cells reproduces; 92 of the 102 balanced cells are reproduced or shifted.
8. **Precision.** 1,788 of the 1,832 generated cells equal the generator output rounded to the printed digits. The other 44 (15-digit sheets) differ in the 15th digit by at most 0.67 of its unit (about 1e-15), which `replay.py` accepts and counts.

## Not explained

- **803 cells** (3,568 numeric cells in these sheets minus 2,685 reproduced and 80 shifted): the short top rows (item 2), whole columns (fig1 c loose and tight, sfig1 c balanced and loose), and parts of other columns. `rngdetect screen` on them (`screen/`: 19 sequences, all indexed generators and seeds) found only two stretches, now in the recipe. They may be measured values or come from a source the screen does not index.
- **The 80 shifted cells** match a generated value plus a constant such as -0.1 or -200; why is unknown.
- **Order of the stream.** The stretches are not in the order of the sheets, and most of the first 48,000 positions are unused here. What else used them is unknown.
- **Other sheets.** Only the seven flagged sheets were analysed here; the screen flagged no other sheet of the workbook.
- **P values** (item 6): Fig. 1e contacts and one Fig. 1g comparison differ from the recomputation; another test variant or other rows are possible.

## Open checks

- Sijia Zhou's Toulouse thesis (first author) is the likely earlier version; its PDF was not located, so no comparison was made.
- The raw confocal data, which the paper says are available from the corresponding author, would show whether the short rows and unreproduced columns are measurements.

## Technical notes

- Position k is the (k+1)-th double of `rand`; it equals `np.random.RandomState(5489).random_sample()`. `replay.py` uses the NumPy form and `replay.m` the MATLAB/Octave form.
- A generated cell is `a + b*u` before rounding; `diff` in `compare.csv` is published minus generated. A derived cell is `1 - the other columns` of the same row from the printed values (rounded to 9 decimals for fig1 e K).
- `recipe.csv` lists each block; `stream_search.py` searches a run of cells for such a block.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-12).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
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
| F1B1 | 41467_2022_33727_MOESM13_ESM.xlsx [fig1 c], column 'balanced' | `np.random.seed(5489)`, then `0.17 + -0.08 * np.random.random_sample(4680)` | `rng('default')`, then `0.17 + -0.08 * rand(4680, 1)` | 4634–4679 | 46 of 46 |
| F1B2 | 41467_2022_33727_MOESM13_ESM.xlsx [fig1 c], column 'balanced' | `np.random.seed(5489)`, then `0.19 + -0.11 * np.random.random_sample(4726)` | `rng('default')`, then `0.19 + -0.11 * rand(4726, 1)` | 4697–4725 | 29 of 29 |
| F1B3 | 41467_2022_33727_MOESM13_ESM.xlsx [fig1 c], column 'balanced' | `np.random.seed(5489)`, then `0.19 + -0.11 * np.random.random_sample(4696)` | `rng('default')`, then `0.19 + -0.11 * rand(4696, 1)` | 4687–4695 | 9 of 9 |
| F2B1 | 41467_2022_33727_MOESM13_ESM.xlsx [fig1 e], column 'tight' | `np.random.seed(5489)`, then `0.058 + -0.058 * np.random.random_sample(569)` | `rng('default')`, then `0.058 + -0.058 * rand(569, 1)` | 475–568 | 94 of 94 |
| F2B2 | 41467_2022_33727_MOESM13_ESM.xlsx [fig1 e], column 'loose' | `np.random.seed(5489)`, then `0.33 + 0.14 * np.random.random_sample(92)` | `rng('default')`, then `0.33 + 0.14 * rand(92, 1)` | 32–91 | 60 of 60 |
| F2B3 | 41467_2022_33727_MOESM13_ESM.xlsx [fig1 e], column 'cables' | `np.random.seed(5489)`, then `0.75 + -0.21 * np.random.random_sample(172)` | `rng('default')`, then `0.75 + -0.21 * rand(172, 1)` | 122–171 | 50 of 50 |
| F2B4 | 41467_2022_33727_MOESM13_ESM.xlsx [fig1 e], column 'loose' | `np.random.seed(5489)`, then `0.38 + 0.08 * np.random.random_sample(32)` | `rng('default')`, then `0.38 + 0.08 * rand(32, 1)` | 0–31 | 32 of 32 |
| F2B5 | 41467_2022_33727_MOESM13_ESM.xlsx [fig1 e], column 'cables' | `np.random.seed(5489)`, then `0.7 + -0.1 * np.random.random_sample(122)` | `rng('default')`, then `0.7 + -0.1 * rand(122, 1)` | 92–121 | 30 of 30 |
| F3B1 | 41467_2022_33727_MOESM13_ESM.xlsx [fig1 g], column 'rear' | `np.random.seed(5489)`, then `0.5 + -0.4 * np.random.random_sample(3391)` | `rng('default')`, then `0.5 + -0.4 * rand(3391, 1)` | 3359–3390 | 32 of 32 |
| F3B2 | 41467_2022_33727_MOESM13_ESM.xlsx [fig1 g], column 'front' | `np.random.seed(5489)`, then `0.22 + -0.06 * np.random.random_sample(2526)` | `rng('default')`, then `0.22 + -0.06 * rand(2526, 1)` | 2495–2525 | 31 of 31 |
| F3B3 | 41467_2022_33727_MOESM13_ESM.xlsx [fig1 g], column 'front' | `np.random.seed(5489)`, then `0.28 + -0.16 * np.random.random_sample(2557)` | `rng('default')`, then `0.28 + -0.16 * rand(2557, 1)` | 2526–2556 | 31 of 31 |
| F3B4 | 41467_2022_33727_MOESM13_ESM.xlsx [fig1 g], column 'cable' | `np.random.seed(5489)`, then `0.55 + -0.19 * np.random.random_sample(2650)` | `rng('default')`, then `0.55 + -0.19 * rand(2650, 1)` | 2619–2649 | 31 of 31 |
| F3B5 | 41467_2022_33727_MOESM13_ESM.xlsx [fig1 g], column 'cable' | `np.random.seed(5489)`, then `0.61 + -0.28 * np.random.random_sample(2681)` | `rng('default')`, then `0.61 + -0.28 * rand(2681, 1)` | 2650–2680 | 31 of 31 |
| F3B6 | 41467_2022_33727_MOESM13_ESM.xlsx [fig1 g], column 'protrusion' | `np.random.seed(5489)`, then `0.3 + -0.3 * np.random.random_sample(3266)` | `rng('default')`, then `0.3 + -0.3 * rand(3266, 1)` | 3235–3265 | 31 of 31 |
| F3B7 | 41467_2022_33727_MOESM13_ESM.xlsx [fig1 g], column 'protrusion' | `np.random.seed(5489)`, then `0.45 + -0.35 * np.random.random_sample(3297)` | `rng('default')`, then `0.45 + -0.35 * rand(3297, 1)` | 3266–3296 | 31 of 31 |
| F3B8 | 41467_2022_33727_MOESM13_ESM.xlsx [fig1 g], column 'rear' | `np.random.seed(5489)`, then `0.35 + -0.35 * np.random.random_sample(3359)` | `rng('default')`, then `0.35 + -0.35 * rand(3359, 1)` | 3328–3358 | 31 of 31 |
| F3B9 | 41467_2022_33727_MOESM13_ESM.xlsx [fig1 g], column 'front' | `np.random.seed(5489)`, then `0.36 + -0.27 * np.random.random_sample(2618)` | `rng('default')`, then `0.36 + -0.27 * rand(2618, 1)` | 2588–2617 | 30 of 30 |
| F3B10 | 41467_2022_33727_MOESM13_ESM.xlsx [fig1 g], column 'cable' | `np.random.seed(5489)`, then `0.7 + -0.39 * np.random.random_sample(2711)` | `rng('default')`, then `0.7 + -0.39 * rand(2711, 1)` | 2681–2710 | 30 of 30 |
| F3B11 | 41467_2022_33727_MOESM13_ESM.xlsx [fig1 g], column 'protrusion' | `np.random.seed(5489)`, then `0.25 + -0.25 * np.random.random_sample(3322)` | `rng('default')`, then `0.25 + -0.25 * rand(3322, 1)` | 3297–3321 | 25 of 25 |
| F3B12 | 41467_2022_33727_MOESM13_ESM.xlsx [fig1 g], column 'rear' | `np.random.seed(5489)`, then `0.6 + -0.6 * np.random.random_sample(3415)` | `rng('default')`, then `0.6 + -0.6 * rand(3415, 1)` | 3391–3414 | 24 of 24 |
| F4B1 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 c], column 'tight' | `np.random.seed(5489)`, then `450 + -90 * np.random.random_sample(5619)` | `rng('default')`, then `450 + -90 * rand(5619, 1)` | 5594–5618 | 25 of 25 |
| F4B2 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 c], column 'tight' | `np.random.seed(5489)`, then `450 + -90 * np.random.random_sample(5631)` | `rng('default')`, then `450 + -90 * rand(5631, 1)` | 5620–5630 | 11 of 11 |
| F5B1 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 d], column 'tight' | `np.random.seed(5489)`, then `0.58 + -0.34 * np.random.random_sample(2115)` | `rng('default')`, then `0.58 + -0.34 * rand(2115, 1)` | 2068–2114 | 47 of 47 |
| F5B2 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 d], column 'loose' | `np.random.seed(5489)`, then `0.42 + -0.21 * np.random.random_sample(1665)` | `rng('default')`, then `0.42 + -0.21 * rand(1665, 1)` | 1621–1664 | 44 of 44 |
| F5B3 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 d], column 'balanced' | `np.random.seed(5489)`, then `0.45 + -0.12 * np.random.random_sample(1308)` | `rng('default')`, then `0.45 + -0.12 * rand(1308, 1)` | 1268–1307 | 40 of 40 |
| F5B4 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 d], column 'middle' | `np.random.seed(5489)`, then `0.47 + -0.33 * np.random.random_sample(1446)` | `rng('default')`, then `0.47 + -0.33 * rand(1446, 1)` | 1410–1445 | 36 of 36 |
| F5B5 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 d], column 'tight' | `np.random.seed(5489)`, then `0.41 + -0.12 * np.random.random_sample(2057)` | `rng('default')`, then `0.41 + -0.12 * rand(2057, 1)` | 2025–2056 | 32 of 32 |
| F5B6 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 d], column 'middle' | `np.random.seed(5489)`, then `0.37 + -0.13 * np.random.random_sample(2209)` | `rng('default')`, then `0.37 + -0.13 * rand(2209, 1)` | 2177–2208 | 32 of 32 |
| F5B7 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 d], column 'middle' | `np.random.seed(5489)`, then `0.46 + -0.26 * np.random.random_sample(2241)` | `rng('default')`, then `0.46 + -0.26 * rand(2241, 1)` | 2209–2240 | 32 of 32 |
| F5B8 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 d], column 'middle' | `np.random.seed(5489)`, then `0.39 + -0.13 * np.random.random_sample(1410)` | `rng('default')`, then `0.39 + -0.13 * rand(1410, 1)` | 1380–1409 | 30 of 30 |
| F5B9 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 d], column 'middle' | `np.random.seed(5489)`, then `0.43 + -0.21 * np.random.random_sample(2363)` | `rng('default')`, then `0.43 + -0.21 * rand(2363, 1)` | 2335–2362 | 28 of 28 |
| F5B10 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 d], column 'balanced' | `np.random.seed(5489)`, then `0.53 + -0.26 * np.random.random_sample(1333)` | `rng('default')`, then `0.53 + -0.26 * rand(1333, 1)` | 1308–1332 | 25 of 25 |
| F5B11 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 d], column 'balanced' | `np.random.seed(5489)`, then `0.7 + -0.44 * np.random.random_sample(1349)` | `rng('default')`, then `0.7 + -0.44 * rand(1349, 1)` | 1333–1348 | 16 of 16 |
| F5B12 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 d], column 'middle' | `np.random.seed(5489)`, then `0.46 + -0.24 * np.random.random_sample(1792)` | `rng('default')`, then `0.46 + -0.24 * rand(1792, 1)` | 1778–1791 | 14 of 14 |
| F5B13 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 d], column 'middle' | `np.random.seed(5489)`, then `0.46 + -0.24 * np.random.random_sample(1805)` | `rng('default')`, then `0.46 + -0.24 * rand(1805, 1)` | 1793–1804 | 12 of 12 |
| F5B14 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 d], column 'loose' | `np.random.seed(5489)`, then `0.62 + -0.5 * np.random.random_sample(1739)` | `rng('default')`, then `0.62 + -0.5 * rand(1739, 1)` | 1728–1738 | 11 of 11 |
| F5B15 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 d], column 'middle' | `np.random.seed(5489)`, then `0.55 + -0.36 * np.random.random_sample(1816)` | `rng('default')`, then `0.55 + -0.36 * rand(1816, 1)` | 1805–1815 | 11 of 11 |
| F5B16 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 d], column 'balanced' | `np.random.seed(5489)`, then `0.37 + -0.12 * np.random.random_sample(1268)` | `rng('default')`, then `0.37 + -0.12 * rand(1268, 1)` | 1258–1267 | 10 of 10 |
| F5B17 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 d], column 'middle' | `np.random.seed(5489)`, then `0.46 + -0.24 * np.random.random_sample(1774)` | `rng('default')`, then `0.46 + -0.24 * rand(1774, 1)` | 1764–1773 | 10 of 10 |
| F5B18 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 d], column 'tight' | `np.random.seed(5489)`, then `0.58 + -0.34 * np.random.random_sample(2067)` | `rng('default')`, then `0.58 + -0.34 * rand(2067, 1)` | 2057–2066 | 10 of 10 |
| F5B19 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 d], column 'middle' | `np.random.seed(5489)`, then `0.47 + -0.35 * np.random.random_sample(1614)` | `rng('default')`, then `0.47 + -0.35 * rand(1614, 1)` | 1605–1613 | 9 of 9 |
| F5B20 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 d], column 'loose' | `np.random.seed(5489)`, then `0.62 + -0.5 * np.random.random_sample(1749)` | `rng('default')`, then `0.62 + -0.5 * rand(1749, 1)` | 1740–1748 | 9 of 9 |
| F5B21 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 d], column 'middle' | `np.random.seed(5489)`, then `0.55 + -0.36 * np.random.random_sample(1847)` | `rng('default')`, then `0.55 + -0.36 * rand(1847, 1)` | 1838–1846 | 9 of 9 |
| F5B22 | 41467_2022_33727_MOESM13_ESM.xlsx [sfig1 d], column 'loose' | `np.random.seed(5489)`, then `0.62 + -0.5 * np.random.random_sample(1762)` | `rng('default')`, then `0.62 + -0.5 * rand(1762, 1)` | 1754–1761 | 8 of 8 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `source_data.csv` | the 3,568 numeric cells of the seven sheets |
| `recipe.csv` | the blocks: sheet, column, rows, stream position, `a`, `b` |
| `replay.py` | NumPy replay; writes `compare.csv`; non-zero exit on a mismatch |
| `replay.m`, `mt19937_seed5489_state.txt` | the same in MATLAB / Octave |
| `checks.py` | the supporting observations above |
| `stream_search.py` | searches the stream for a run of cells |
| `compare.csv` | published, generated, difference per cell |
| `screen/` | screen of the unreproduced columns |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Acknowledgements). "This work was supported by Scientifiques de la Fondation ARC (grant number PJA 20171206526, PJA20191209714), to X.W.; the National Natural Science Foundation of China (grant number 82070630) to B.Y.; the National Natural Science Foundation of China (grant number 82170634) to P. L.; the National Natural Science Foundation of China (grant number 81971764 to Q.G.). PhD fellowship from China Scholarship Council (CSC) to support the PhD study of S.Z. and L.C.."
