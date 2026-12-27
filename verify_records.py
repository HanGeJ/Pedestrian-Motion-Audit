"""Check archived summary tables with the Python standard library, without training or sampling."""
from collections import defaultdict
from decimal import Decimal
import csv
import hashlib
import itertools
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
R18 = ROOT / "reproduction/R18/results"
R20 = ROOT / "reproduction/R20/tables"
FIG = ROOT / "artwork/src/data"


def require(condition, label):
    if not condition:
        raise ValueError(label)


def close(x, y, label):
    require(math.isclose(float(x), float(y), rel_tol=1e-10, abs_tol=1e-9), (label, x, y))


def read(folder, name):
    with (folder / (name + ".csv")).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def one(rows, **values):
    row, = (r for r in rows if all(r[k] == v for k, v in values.items()))
    return row


def spanish_comparison():
    settings = read(R20.parent / "evidence/review", "bounds")
    require(len(settings) == 10 and sum(int(r["N"]) for r in settings) == 103813, "window count")
    choices = [r for r in read(R18, "choices") if r["domain"] == "spain"]
    require(len(choices) == 2 and all(r["R13"] == "Bjerk" for r in choices), "Spanish rule")
    data = read(R18, "metrics")
    rule, d24 = [one(data, domain="spain", policy="score", method=m) for m in ("Bjerk", "D24")]
    effects = read(R18, "intervals")
    for metric, name in [("ADE", "Gain"), ("speed", "dRuleSpeed")]:
        delta = float(rule[metric]) - float(d24[metric])
        close(delta, one(effects, domain="spain", contrast=name)["estimate"], metric)
        close(delta, one(read(FIG, "Fig3d_Position_and_motion"), setting="Spain_groups",
                         metric=metric)["jerk_minus_D24"], "Fig. 3d")
        print(f"R18 Spain, groups | minimum jerk minus D24 | {metric} {delta:+.2f} "
              + ("cm" if metric == "ADE" else "cm/s"))


def selection_check():
    groups = defaultdict(list)
    for r in read(R20, "validation"):
        groups[r["menu"], r["domain"], r["fold"]].append(r)
    decisions = read(R20, "decisions")
    expected = set(itertools.product(("common18","index18"), ("station","solo","spain","japan"), ("0","1")))
    require(set(groups) == expected and len(decisions) == 16, "decision keys")
    for (policy, source, fold), rows in groups.items():
        require(len(rows) == len({r["model"] for r in rows}) == 18, "18 methods")
        require(all(r["eligible"] == "True" for r in rows), "eligibility")
        require(len({r["locked_fde"] for r in rows}) == 1, "shared endpoint")
        d = one(decisions, menu=policy, domain=source, fold=fold)
        for column, field in [("ade","baseline"), ("motion","winner")]:
            values = [Decimal(r[column]) for r in rows]
            require(all(v.is_finite() for v in values), "validation loss")
            require(rows[values.index(min(values))]["model"] == d[field], (policy, source, fold, field))
    require(decisions == read(FIG, "Fig6a_Choices"), "Fig. 6a choices")
    print("R20 | 288 rows, 576 stored validation means, 16 selection pairs verified.")


def contrasts():
    results = read(R20, "results")
    cols = ("menu", "domain", "view", "metric")
    key = lambda r: tuple(r[c] for c in cols)
    indexed = {key(r): r for r in results}
    require(len(indexed) == len(results) == 160, "outcomes")
    counts = defaultdict(int)
    for r in results:
        gain = float(r["base"]) - float(r["selected"])
        close(gain, r["gain"], key(r))
        if r["metric"] == "locked_fde":
            close(gain, 0, "FDE")
        if r["simlo"]:
            h = float(r["critical"]) * float(r["se"])
            close(gain-h, r["simlo"], "lower")
            close(gain+h, r["simhi"], "upper")
            counts[r["menu"]] += 1
    require(dict(counts) == {"common18":24, "index18":24}, "interval counts")
    plot = read(FIG, "Fig6bcd_Motion_and_position")
    require(len(plot) == 128 and {key(r) for r in plot} ==
            {key(r) for r in results if r["metric"] != "locked_fde"}, "Fig. 6 rows")
    for r in plot:
        require(indexed[key(r)] == r, key(r))
    for name, menu in [("Search","common18"), ("Fixed","index18")]:
        r = indexed[menu,"spain","0","speed"]
        print(f"Fig. 6 | {name}: {float(r['base']):.2f} minus {float(r['selected']):.2f}"
              f" = {float(r['gain']):+.2f} cm/s (ADE choice minus DIME choice).")
    print("PASS. Summary arithmetic and figure records agree. No per-window data used.")


if __name__ == "__main__":
    for line in (ROOT / "tables.sha256").read_text(encoding="ascii").splitlines():
        digest, path = line.split("  ", 1)
        require(hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest, path)
    spanish_comparison()
    selection_check()
    contrasts()
