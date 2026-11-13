"""Regenerate the "Sample 1" VIM' and VIM'' values of the Fig.7f sheet of the Source Data file in
PMC11246512 from MATLAB's default random stream.

Paper: Liu Y., Herr A. E. "DropBlot: single-cell western blotting of chemically fixed cancer
cells." Nature Communications 2024; 15: 5888. https://doi.org/10.1038/s41467-024-50046-0

Source data: 41467_2024_50046_MOESM4_ESM.xlsx, sheet "Fig.7f", columns C and D (Sample 1,
"VIM'" and "VIM''"), transcribed with the rest of the sheet into fig7f.csv.

MATLAB's `rand` at startup (equivalently `rng('default')`) is the Mersenne Twister seeded with
5489, and each double is built from two 32-bit outputs exactly as NumPy's legacy
`RandomState.random_sample` builds it. So `np.random.RandomState(5489).random_sample()` gives the
same doubles as MATLAB's `rand` in a fresh session. `replay.m` is the MATLAB/Octave version.

Run:  python replay.py      (needs only numpy; exits non-zero if any cell fails)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# --- the generating recipe ---------------------------------------------------------------
A, B = 0.1006, 9.8999        # value = round(A + B*u, 2): uniform on about [0.1, 10]
u = np.random.RandomState(5489).random_sample(2821)   # MATLAB: rng('default'); u = rand(2821,1)
# column -> (first stream position, number of values); positions are 0-based draws after seeding
COLUMNS = {"Sample 1 VIM'": (1907, 457), "Sample 1 VIM''": (2364, 457)}

# --- compare with the published source data ----------------------------------------------
rows = list(csv.DictReader(open(HERE / "fig7f.csv", encoding="utf-8")))
out = [{"sheet_row": r["sheet_row"]} for r in rows if r["Sample 1 VIM'"] != ""]
n_ok = n_cells = 0
print(f"{'column':>16} | {'stream draws':>12} | matched | max |diff| (published - exact generated)")
for name, (s0, n) in COLUMNS.items():
    pub = [float(r[name]) for r in rows if r[name] != ""]
    assert len(pub) == n, (name, len(pub))
    gen = A + B * u[s0:s0 + n]                      # exact generator output, before rounding
    ok = np.abs(np.round(gen, 2) - np.array(pub)) < 1e-9     # printed value = round(generated, 2)
    for i in range(n):
        d = pub[i] - gen[i]
        out[i][f"{name}_published"] = repr(pub[i])
        out[i][f"{name}_generated"] = repr(float(gen[i]))
        out[i][f"{name}_diff"] = "0" if d == 0 else f"{d:.2e}"
    n_ok += int(ok.sum())
    n_cells += n
    print(f"{name:>16} | {f'{s0}-{s0 + n - 1}':>12} | {int(ok.sum()):>3}/{n:<3} | {np.abs(np.array(pub) - gen).max():.2e}")

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print("\nfirst rows, published vs generated (VIM' | VIM''):")
c1, c2 = "Sample 1 VIM'", "Sample 1 VIM''"
for r in out[:5]:
    print(f"  row {r['sheet_row']:>3}: {float(r[c1 + '_published']):5.2f} {float(r[c2 + '_published']):5.2f}"
          f"   generated {float(r[c1 + '_generated']):.6f} {float(r[c2 + '_generated']):.6f}")
print(f"\n{n_ok} of {n_cells} cells reproduced (Fig.7f Sample 1 VIM' and VIM'', rounded to 2 decimals).")
sys.exit(0 if n_ok == n_cells else 1)
