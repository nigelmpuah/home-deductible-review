"""Reconcile per-claim settlements with annual totals for the fixed test portfolio."""
import argparse
import csv
import shutil
from collections import Counter
from pathlib import Path
from src.contracts import calculate, cents

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures"


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def inputs():
    spec = read_rows(ROOT / "assumptions.csv")
    a = {r["parameter"]: r["value"] for r in spec}
    if len(spec) != len(a) or a["book"] != "synthetic_fixed" or a["policy_years"] != "1":
        raise ValueError("Expected a single-year fixed synthetic book and unique parameters")
    return (read_rows(FIX / "synthetic_households.csv"),
            read_rows(FIX / "synthetic_claims.csv"), a)


def usd(n):
    return f"{n // 100}.{n % 100:02d}"


def check(hh, claims, detail, annual):
    original = sum(cents(r["loss_usd"]) for r in claims)
    keys = {r["household_id"] for r in hh}
    ids = {r["claim_id"] for r in claims}
    options = sorted({r[2] for r in annual})
    if len(options) != 3:
        raise ValueError("Expected three deductible options")
    summary = []
    for d in options:
        by_claim = [r for r in detail if r[2] == d]
        by_home = [r for r in annual if r[2] == d]
        if Counter(r[0] for r in by_claim) != Counter(ids):
            raise ValueError("Claim key mismatch")
        if Counter(r[0] for r in by_home) != Counter(keys):
            raise ValueError("Household key mismatch")
        if any(r[-3] != r[-2] + r[-1] for r in by_claim + by_home):
            raise ValueError("Loss conservation failed")
        for key, group, _, n, loss, paid, retained in by_home:
            selected = [r for r in by_claim if r[1] == key]
            if n != len(selected) or (loss, paid, retained) != tuple(
                    sum(r[i] for r in selected) for i in (3, 4, 5)):
                raise ValueError("Household detail mismatch for " + key)
        loss, paid, retained = (sum(r[i] for r in by_home) for i in (4, 5, 6))
        if loss != original or paid + retained != original:
            raise ValueError("Source loss does not reconcile")
        summary.append((d, original, paid, retained, original - paid - retained))
    return summary


def export(folder, filename, header, rows, money):
    with (folder / filename).open("x", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header.split())
        for row in rows:
            w.writerow([usd(x) if j in money else x for j, x in enumerate(row)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="New output folder. Existing paths are refused.")
    folder = parser.parse_args().out
    hh, claims, a = inputs()
    detail, annual = calculate(hh, claims, a)
    summary = check(hh, claims, detail, annual)
    print(f"SYNTHETIC | {len(hh)} households | {len(claims)} claims | "
          f"{len(detail)} claim-option rows | {len(annual)} household-option rows")
    print("deductible_usd loss_usd paid_usd retained_usd difference_usd")
    for row in summary:
        print(" ".join(map(usd, row)))
    print("PASS | each option reconciles to original losses")
    if folder is not None:
        try:
            folder.mkdir(parents=True, exist_ok=False)
        except FileExistsError:
            raise SystemExit("Stopped: output path exists. Choose a new folder.")
        export(folder, "synthetic_per_claim.csv",
               "claim_id household_id deductible_usd loss_usd paid_usd retained_usd",
               detail, {2, 3, 4, 5})
        export(folder, "synthetic_per_household.csv",
               "household_id risk_group deductible_usd claim_count loss_usd paid_usd retained_usd",
               annual, {2, 4, 5, 6})
        export(folder, "synthetic_conservation.csv",
               "deductible_usd loss_usd paid_usd retained_usd difference_usd",
               summary, set(range(5)))
        shutil.copyfile(ROOT / "assumptions.csv", folder / "assumptions.csv")
        print("Saved:", folder)


if __name__ == "__main__":
    main()
