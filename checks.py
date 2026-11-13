"""Consistency checks for the Fig.7f Source Data reproduction in PMC11246512. They need no
generator except where stated (the stream is NumPy's legacy MT19937, as in replay.py).

Run:  python checks.py      (needs only numpy)
"""

import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def load(name):
    rows = list(csv.DictReader(open(HERE / name, encoding="utf-8")))
    cols = {k: [float(r[k]) if r[k] != "" else None for r in rows] for k in rows[0] if k != "sheet_row"}
    return cols


f7f, f7c, f7e = load("fig7f.csv"), load("fig7c.csv"), load("fig7e.csv")


def vals(c):
    return [x for x in c if x is not None]


S = np.random.RandomState(5489).random_sample(60000)

print("1. Fig.7c (the intensity sheet) has no values for Sample 1 VIM' and VIM''")
for k in ["EpCAM", "VIM'", "VIM''", "HER2"]:
    print(f"   Fig.7c Sample 1 {k:6}: {len(vals(f7c['Sample 1 ' + k])):4d} values")
same = vals(f7c["Sample 1 EpCAM"]) == vals(f7f["Sample 1 EpCAM"])
print(f"   Fig.7f Sample 1 EpCAM equals Fig.7c Sample 1 EpCAM, value for value: {same} "
      f"({len(vals(f7f['Sample 1 EpCAM']))} values)")

print("\n2. Sample 1 VIM' and VIM'' in Fig.7f all lie below the caption's negative threshold (10)")
for k in ["VIM'", "VIM''"]:
    v = np.array(vals(f7f["Sample 1 " + k]))
    print(f"   {k:5}: n={len(v)}, min {v.min():.2f}, max {v.max():.2f}, values >= 10: {int((v >= 10).sum())}, "
          f"distinct values {len(set(v))}")

print("\n3. Which linear maps value = round(a + b*u, 2) reproduce all 914 cells (u = draws 1907-2820)?")
v = np.array(vals(f7f["Sample 1 VIM'"]) + vals(f7f["Sample 1 VIM''"]))
u = S[1907:2821]
for a, b in [(0.1006, 9.8999), (0.1005, 9.9), (0.1, 9.9), (0.1, 10.0), (0.0, 10.0), (0.1, 9.89)]:
    k = int((np.abs(np.round(a + b * u, 2) - v) < 1e-9).sum())
    print(f"   a={a:<7} b={b:<7}: {k:3d} of 914")
print("   (the roundest pair that reproduces every cell is a=0.1006, b=9.8999; a=0.1005, b=9.9 also does;")
print("    0.1 + 9.9*u, the 'natural' uniform(0.1, 10), misses cells, so the exact constants are not known)")

print("\n4. The other samples in Fig.7f: values below 10 against values in Fig.7c")
for s in [2, 3, 5]:
    for k in ["VIM'", "VIM''"]:
        col = vals(f7f[f"Sample {s} {k}"])
        c7 = set(vals(f7c[f"Sample {s} {k}"]))
        lo = [x for x in col if x < 10]
        hi = [x for x in col if x >= 10]
        print(f"   Sample {s} {k:5}: n={len(col):3d}, <10: {len(lo):3d} (in Fig.7c: {sum(x in c7 for x in lo):3d}), "
              f">=10: {len(hi):3d} (in Fig.7c: {sum(x in c7 for x in hi):3d})")
    e7f, e7c = vals(f7f[f"Sample {s} EpCAM"]), vals(f7c[f"Sample {s} EpCAM"])
    print(f"   Sample {s} EpCAM: Fig.7f equals Fig.7c: {e7f == e7c} ({len(e7f)} values)")
print("   Sample 4: no EpCAM+ cells in Fig.7f: ", len(vals(f7f["Sample 4 EpCAM"])), "values")

print("\n5. Do the other Fig.7f columns contain runs of this stream? (5-value windows, map 0.1006 + 9.8999u,")
print("   first 60000 draws of seed 5489; columns of 8 or more values)")
G = np.round(0.1006 + 9.8999 * S, 2)
W = 5
index = {}
for p in range(len(G) - W):
    index.setdefault(tuple(G[p:p + W]), []).append(p)
for sheet, data in (("Fig.7f", f7f), ("Fig.7e", f7e)):
    for k, c in data.items():
        if "EpCAM" in k or "HER2" in k or len(vals(c)) < 8:
            continue
        c = vals(c)
        hits = sum(tuple(np.round(c[i:i + W], 2)) in index for i in range(len(c) - W))
        print(f"   {sheet} {k:16}: {hits:3d} of {len(c) - W} windows found in the stream")

print("\n6. Quadrant percentages printed in Fig.7f (read from the PDF) against the sheet, as % of total cells")
# (total cells per sample from the figure, labels as printed: -/- , +/- , -/+ , +/+ for VIM'/VIM'')
LABEL = {1: (1996, [22.6, 0, 0, 0]), 2: (1219, [41.1, 14.4, 0, 0]), 3: (707, [24.8, 9.6, 5.2, 2.3]),
         5: (1442, [30.5, 27.6, 0, 0])}
for s, (tot, lab) in LABEL.items():
    a, b = vals(f7f[f"Sample {s} VIM'"]), vals(f7f[f"Sample {s} VIM''"])
    for thr in (10, 100):
        q = [0, 0, 0, 0]
        for x, y in zip(a, b):
            q[(x >= thr) + 2 * (y >= thr)] += 1     # 0: -/-, 1: +/-, 2: -/+, 3: +/+
        pct = [round(100 * n / tot, 1) for n in q]
        print(f"   Sample {s}, threshold {thr:3d}: sheet -/- +/- -/+ +/+ = {pct}  (figure: {lab})")
print("   Fig.7g labels Sample 1 EpCAM+ n = 452; the Fig.7f sheet has", len(vals(f7f['Sample 1 EpCAM'])),
      "rows (452/1996 = 22.6%, 457/1996 = 22.9%)")
