"""Write the first two validation choices and the unrounded margin in Supplementary Table 10."""
import csv
from decimal import Decimal
from pathlib import Path
import sys

root = Path(__file__).resolve().parent / "reproduction/R20/tables"
def read_rows(name):
    with (root / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))

data = read_rows("validation.csv")
decisions = read_rows("decisions.csv")
writer = csv.writer(sys.stdout)
writer.writerow(["policy", "source", "fold", "score", "first", "first_score",
                 "second", "second_score", "gap", "validation_windows"])
for menu, label in [("common18", "Search"), ("index18", "Fixed")]:
    for domain, source in [("station", "Eindhoven"), ("solo", "Spain, solo"),
                           ("spain", "Spain, groups"), ("japan", "Japan, groups")]:
        for fold in ("0", "1"):
            def matches(row):
                return (row["menu"], row["domain"], row["fold"]) == (menu, domain, fold)
            candidates = list(filter(matches, data))
            decision, = filter(matches, decisions)
            if len(candidates) != 18 or len({r["model"] for r in candidates}) != 18:
                raise ValueError("Each fold requires 18 distinct methods")
            for score, column, unit in [("ade", "baseline", "ADE_cm"), ("motion", "winner", "DIME_cm_s")]:
                a, b = sorted(candidates, key=lambda row: Decimal(row[score]))[:2]
                if a["model"] != decision[column]:
                    raise ValueError("Recorded decision and ranking disagree")
                x, y = (Decimal(row[score]) * 100 for row in (a, b))
                writer.writerow([label, source, int(fold) + 1, unit, a["model"], x, b["model"], y,
                                 (Decimal(b[score])-Decimal(a[score]))*100, a["nval"]])
