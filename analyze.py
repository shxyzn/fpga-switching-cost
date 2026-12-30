"""Reproduce Tables 2–4 with Python 3.10+. No board access."""
import csv
from pathlib import Path
from statistics import median
import sys
from urllib.request import urlopen

REV = "ea7e92e8cc913f949c254ad6596a52589afcf817"


def read(path):
    if len(sys.argv) > 1:
        data = (Path(sys.argv[1]) / "reports" / path).read_bytes()
    else:
        url = f"https://raw.githubusercontent.com/shxyzn/fpga.github.io/{REV}/reports/{path}"
        with urlopen(url, timeout=30) as response:
            data = response.read()
    return list(csv.DictReader(data.decode("utf-8-sig").splitlines()))


def gap(row, left="cumulative", right="always_B"):
    return float(row[left + "_s"]) - float(row[right + "_s"])


traces = read("2026-12-28/traces.csv")
groups = {}
for r in traces:
    if r["stage"] == "H" and r["initial"] == "A" and int(r["n"]) == 300_000_000:
        rep, condition = r["trace"].split("_")
        key = r["day"], r["visit"], rep
        group = groups.setdefault(key, {})
        assert condition not in group
        group[condition] = r

assert len(groups) == 40
days = sorted({key[0] for key in groups})
assert len(days) == 5
print("Table 2: jobs, immediate gain, cumulative gain, wins, predicted delay, observed delay (s)")
for j, label, prefix in [(1,"s01",0), (2,"s02",150), (3,"s03",200),
                         (6,"s06",250), (10,"n10",240)]:
    rows = [g[label] for g in groups.values()]
    assert all(int(r["jobs"]) == j for r in rows)
    gains = [gap(r,"stay","cumulative") for r in rows]
    print(j, round(median(gap(r,"stay") for r in rows),3),
          round(median(gains),3), sum(x > 0 for x in gains),
          round(prefix * 0.015,3), round(median(map(gap,rows)),3))

print("Table 3: split minus single, adjusted for immediate B (s)")
for label in ["s02","s03"]:
    diffs = {k: gap(g[label]) - gap(g["s01"]) for k,g in groups.items()}
    by_day = [[x for k,x in diffs.items() if k[0] == d] for d in days]
    assert all(len(xs) == 8 for xs in by_day)
    print(label, [round(median(xs),3) for xs in by_day],
          "pooled median", round(median(diffs.values()),3),
          "positive", sum(x > 0 for x in diffs.values()))

h = read("2026-12-30/h.csv")
print("Table 4: visit, small-first delay, large-first delay, contrast, B-only difference (s)")
for visit in ["1","2","3"]:
    pair = {r["setting"]:r for r in h if r["visit"] == visit and r["initial"] == "A"}
    small, large = pair["83+217"], pair["217+83"]
    control = float(large["always_B_s"]) - float(small["always_B_s"])
    print(visit, *(round(x,4) for x in (gap(small),gap(large),gap(large)-gap(small),control)))
