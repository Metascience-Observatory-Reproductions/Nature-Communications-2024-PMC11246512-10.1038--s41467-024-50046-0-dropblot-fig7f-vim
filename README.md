# Reproducing data in "DropBlot: single-cell western blotting of chemically fixed cancer cells" with a random number generator

**Summary**

- **914 cells reproduced.** In the Source Data workbook, sheet `Fig.7f`, the Sample 1 columns "VIM'" and "VIM''" (457 cells each, C4:D460) equal the output of MATLAB's default random stream, rounded to two decimals.
- **Recipe.** `rng('default'); u = rand(2821,1);` then `0.1006 + 9.8999*u` on draws 1908-2364 (VIM') and 2365-2821 (VIM''), i.e. uniform on about 0.1 to 10.
- **What the paper says.** Fig. 7f is a cell-gating plot of EpCAM+ cells by VIM' and VIM'' intensity, with "The protein target was considered as negative when the intensity was less than 10." The paper does not say any value was simulated or replaced.
- **Supporting observation.** The sheet with the raw intensities (`Fig.7c`) has no values at all for Sample 1 VIM' and VIM''; the same cells in Fig.7f hold the generated numbers, all below 10. The EpCAM column next to them is identical in both sheets.

## Paper

Liu Y., Herr A. E. "DropBlot: single-cell western blotting of chemically fixed cancer cells." *Nature Communications* 2024; 15: 5888. [doi:10.1038/s41467-024-50046-0](https://doi.org/10.1038/s41467-024-50046-0) · [Europe PMC](https://europepmc.org/article/PMC/PMC11246512).

## Dataset

The Source Data file (`41467_2024_50046_MOESM4_ESM.xlsx`) has one sheet per figure panel. Sheet `Fig.7f` lists, for each of five patient-derived samples, the single-cell intensities of VIM', VIM'' and EpCAM for the EpCAM+ cells. `fig7f.csv` transcribes the whole sheet and `fig7c.csv` the sheet `Fig.7c`, which lists EpCAM, VIM', VIM'' and HER2 intensities per sample.

The Fig. 7 legend (Results, "DropBlot analysis of single PFA- and methanol-fixed patient-derived dissociated cancer cells") reads: "f Cell gating using DropBlot. EpCAM+ positive cells were further classified based on the expression levels of VIM’ and VIM”. The protein target was considered as negative when the intensity was less than 10. Gate threshold intensity: 100; Background threshold intensity: 10." It ends "Source data are provided as a Source Data file." The Data availability statement says "Source data are provided with this paper." The text on Sample #1 says: "While 0% (n = 0 cells, total: 1996) of Sample #1 cells and 7.5% (n = 91 cells, total: 1219) of Sample #2 cells co-expressed VIM’, there were no cells detectable that expressed the VIM” proteoform". Methods (Immunoprobing and fluorescence imaging): "Images were analyzed using custom analysis scripts in MATLAB (MathWorks, Natick, MA)."

## Finding

```matlab
rng('default')                       % or a fresh MATLAB session (Mersenne Twister, seed 5489)
u    = rand(2821, 1);
vim1 = round(0.1006 + 9.8999*u(1908:2364), 2);   % Sample 1 VIM',  rows 4-460
vim2 = round(0.1006 + 9.8999*u(2365:2821), 2);   % Sample 1 VIM'', rows 4-460
```

- Both columns are one consecutive stretch of the stream (draws 1907-2820, counting from 0), VIM' first. The 1,907 draws before it are not found in this sheet.
- The values are uniform on about 0.1-10 (minimum 0.10, maximum 9.99). The constants are not unique: `0.1005 + 9.9*u` also reproduces every cell, while `0.1 + 9.9*u` misses 44 of 914 (check 3).
- The paper does not say these values were simulated, replaced or drawn at random. The only randomisation it mentions is of treatments across microwells (Statistics and reproducibility).
- No other column of the sheet is reproduced: the EpCAM column is real-looking intensity data (1146-4861) and the other samples' VIM columns are not on this stream (check 5).

Run `python replay.py` (NumPy only; `octave --no-gui --quiet replay.m` for MATLAB/Octave). It writes `compare.csv`, exits non-zero on any mismatch, and prints:

    914 of 914 cells reproduced (Fig.7f Sample 1 VIM' and VIM'', rounded to 2 decimals).

## Published vs generated values

First five and last three rows (from `compare.csv`, which has all 457 rows):

<table>
<tr><th rowspan="2">sheet row</th><th colspan="3">Sample 1 VIM'</th><th colspan="3">Sample 1 VIM''</th></tr>
<tr><th>published</th><th>generated, rounded</th><th>generated, exact</th><th>published</th><th>generated, rounded</th><th>generated, exact</th></tr>
<tr><td>4</td><td>7.41</td><td>7.41</td><td>7.412274</td><td>1.15</td><td>1.15</td><td>1.145645</td></tr>
<tr><td>5</td><td>8.07</td><td>8.07</td><td>8.071132</td><td>5.98</td><td>5.98</td><td>5.979434</td></tr>
<tr><td>6</td><td>0.77</td><td>0.77</td><td>0.766098</td><td>2.9</td><td>2.90</td><td>2.899574</td></tr>
<tr><td>7</td><td>9.51</td><td>9.51</td><td>9.513329</td><td>1.64</td><td>1.64</td><td>1.637279</td></tr>
<tr><td>8</td><td>5.03</td><td>5.03</td><td>5.026563</td><td>0.11</td><td>0.11</td><td>0.107121</td></tr>
<tr><td>458</td><td>4.08</td><td>4.08</td><td>4.081237</td><td>0.99</td><td>0.99</td><td>0.987749</td></tr>
<tr><td>459</td><td>3.02</td><td>3.02</td><td>3.022860</td><td>8.28</td><td>8.28</td><td>8.277576</td></tr>
<tr><td>460</td><td>3.13</td><td>3.13</td><td>3.134887</td><td>3.96</td><td>3.96</td><td>3.957472</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **The raw-intensity sheet is empty for these cells.** `Fig.7c` holds 457 Sample 1 EpCAM and 527 HER2 intensities but none for VIM' or VIM''. The 457 EpCAM values in `Fig.7f` equal those in `Fig.7c`, value for value. The cells that hold generated numbers in `Fig.7f` therefore have no counterpart among the measurements.
2. **Everything is below the "negative" threshold.** All 914 generated values are under 10 (none reach 10), the threshold the legend gives for a target to count as negative. This agrees with the text: no Sample #1 cell expressed VIM' or VIM''.
3. **Constants.** `0.1006 + 9.8999*u` and `0.1005 + 9.9*u` reproduce 914 of 914; `0.1 + 9.9*u` gives 870; `0.1 + 10*u` gives 60.
4. **Other samples show the same pattern, with a different source.** In Samples 2, 3 and 5 the VIM columns mix values at or above 10 with values below 10. None of the values below 10 (478, 677, 177, 242, 396 and 775 in Sample 2 VIM'/VIM'', Sample 3 VIM'/VIM'', Sample 5 VIM'/VIM'') occurs in the same sample's column in `Fig.7c`; most values at or above 10 do (150 of 199, 84 of 119, 53 of 54 and 398 of 442 in Sample 2 VIM', Sample 3 VIM', Sample 3 VIM'' and Sample 5 VIM'; 0 of 63 in Sample 5 VIM''). No generated run is found for any of them (check 5).
5. **No other column is on this stream.** A search for 5-value windows of the same map over the first 60,000 draws finds 452 of 452 windows in each reproduced column and none in the six other Fig.7f VIM columns or in the eight VIM columns of `Fig.7e` (`fig7e.csv`, HER2+ cells). `rngdetect screen --gpu --deep` on `fig7f.csv` (saved as `screen/fig7f_screen.json`) reports only the two Sample 1 columns.
6. **The printed percentages.** Fig. 7f prints, for Sample 1, 22.6% of 1996 cells in the VIM'-/VIM''- quadrant, and Fig. 7g gives n = 452 EpCAM+ cells; the sheet has 457 rows (22.9%). For Sample 5 the printed 30.5% and 27.6% equal the sheet counts at the gate of 100; Sample 3 is within 0.1 percentage points per quadrant; Sample 2's 41.1% and 14.4% match neither threshold (43.2% and 12.3% at 100). The printed labels were read from the PDF figure.

## Not explained

- **The 1,907 draws before the block and everything after draw 2820.** They do not appear in this sheet; a longer script that drew other values first would explain it.
- **The VIM values below 10 in Samples 2, 3 and 5**, and the 63 values of 10-10.8 in Sample 5 VIM'', which are not in `Fig.7c` and not on this stream. They may come from another seed, another distribution or another program.
- **The 5 cells of difference** between 457 rows and n = 452 in Fig. 7g.
- **Why the cells hold generated numbers.** One possibility is that undetected targets were filled with random placeholders below the threshold so that they appear on the logarithmic axes of Fig. 7f; the paper does not say so. In that case the gating figure would plot placeholders rather than measured intensities for Sample 1.

## Open checks

- Whether the authors' code (the GitHub and Zenodo links in "Code availability") generates these values; it was not fetched.
- Whether the bioRxiv preprint of this work (doi:10.1101/2023.09.04.556277, PMC10508777) contains the same sheet; it was not available from the Open Access bucket.
- Why `Fig.7e` (HER2+ cells), which has the same structure, holds small VIM values that are not on this stream (check 5).

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-10).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the values entered the Source Data file.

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
| F1B1 | 41467_2024_50046_MOESM4_ESM.xlsx [Fig.7f], column 'Sample 1' | `np.random.seed(5489)`, then `0.1006 + 9.8999 * np.random.random_sample(2364)` | `rng('default')`, then `0.1006 + 9.8999 * rand(2364, 1)` | 1907–2363 | 457 of 457 |
| F1B2 | 41467_2024_50046_MOESM4_ESM.xlsx [Fig.7f], column 'VIM''' | `np.random.seed(5489)`, then `0.1006 + 9.8999 * np.random.random_sample(2821)` | `rng('default')`, then `0.1006 + 9.8999 * rand(2821, 1)` | 2364–2820 | 457 of 457 |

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
| `README.md` | the paper, the values, the generating recipe, checks, what is not explained, status |
| `fig7f.csv`, `fig7c.csv`, `fig7e.csv` | the Source Data sheets `Fig.7f`, `Fig.7c` and `Fig.7e`, transcribed with their column names |
| `replay.py` | regenerates the 914 values with NumPy and compares every cell; writes `compare.csv`; exits non-zero on any mismatch |
| `replay.m`, `mt19937_seed5489_state.txt` | the same recipe in MATLAB / GNU Octave (the state file seeds Octave's generator) |
| `checks.py` | the supporting observations above |
| `compare.csv` | published, generated and difference for every reproduced cell |
| `screen/fig7f_screen.json` | saved output of the `rngdetect` screen of `fig7f.csv` |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Acknowledgements). "This work was funded by the National Institutes of Health (NIH) R01CA20301 (A.E.H.)."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
