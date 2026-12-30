"""Python 3.10+. Run directly or pass a local traces.csv as argv[1]."""
import csv
from statistics import median
from urllib.request import urlopen
from pathlib import Path
import sys

URL = ("https://raw.githubusercontent.com/shxyzn/fpga.github.io/"
       "ea7e92e8cc913f949c254ad6596a52589afcf817/reports/2026-12-28/traces.csv")
if len(sys.argv) > 1:
    data = Path(sys.argv[1]).read_bytes()
else:
    with urlopen(URL, timeout=30) as response:
        data = response.read()

rows = [r for r in csv.DictReader(data.decode("utf-8-sig").splitlines())
        if r["initial"] == "A" and r["stage"] == "H"]
assert len(rows) == 560
print("trace  pairs  switches(current,cum)  median(cum-current)  current wins/ties/losses(50ms)  daily medians  median(cum-immediate)")
for name in "s01 s02 s03 s06 n04 n07 n08 n09 n10 n12 n16 n17 n18 n24".split():
    subset = [r for r in rows if r["trace"].split("_")[1] == name]
    assert len(subset) == len({(r["visit"], r["trace"]) for r in subset}) == 40
    def delta(r, other="early"):
        return float(r["cumulative_s"]) - float(r[other + "_s"])
    ds = [delta(r) for r in subset]
    wins, losses = sum(x > .05 for x in ds), sum(x < -.05 for x in ds)
    days = sorted({r["day"] for r in subset})
    assert len(days) == 5
    daily = [median(delta(r) for r in subset if r["day"] == day) for day in days]
    changes = [sum(float(r[p+"_switch_s"]) > 0 for r in subset)
               for p in ("early", "cumulative")]
    print(name, len(ds), changes, round(median(ds), 3), (wins,40-wins-losses,losses),
          [round(x,3) for x in daily], round(median(delta(r,"always_B") for r in subset),3))
