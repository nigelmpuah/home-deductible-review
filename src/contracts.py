"""Per-claim settlement for synthetic policies. All amounts are integer cents."""
from collections import Counter
from decimal import Decimal, InvalidOperation


def cents(value):
    """Read an exact nonnegative USD amount without rounding a sub-cent input."""
    try:
        x = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError("Invalid USD amount") from exc
    if not x.is_finite() or x < 0 or x * 100 != (x * 100).to_integral_value():
        raise ValueError("Use a finite nonnegative amount in whole cents")
    return int(x * 100)


def settle(loss, deductible, cap):
    """Return (insurer payment, household retention) for one claim in cents."""
    if any(type(x) is not int or x < 0 for x in (loss, deductible, cap)):
        raise ValueError("Contract inputs must be nonnegative integer cents")
    paid = min(max(loss - deductible, 0), cap)
    return paid, loss - paid


def calculate(households, claims, assumptions):
    """Return claim rows and household rows for each alternative, in cents."""
    groups = {}
    for row in households:
        key = row["household_id"].strip()
        if not key or key in groups:
            raise ValueError("Empty or duplicate household ID")
        groups[key] = row["risk_group"]
    if Counter(groups.values()) != {k: int(assumptions[k]) for k in ("standard", "elevated")}:
        raise ValueError("Household mix does not match the fixed test book")

    options = [cents(assumptions["deductible_" + k]) for k in ("low", "middle", "high")]
    if not options[0] < options[1] < options[2]:
        raise ValueError("Deductibles must be distinct and increasing")
    cap = cents(assumptions["payment_cap"])
    records = []
    seen = set()
    for row in claims:
        claim = row["claim_id"].strip()
        key = row["household_id"].strip()
        if not claim or claim in seen:
            raise ValueError("Empty or duplicate claim ID")
        if key not in groups:
            raise ValueError("Unknown household for " + claim)
        seen.add(claim)
        records.append((claim, key, cents(row["loss_usd"])))

    detail, annual = [], []
    for d in options:
        # Start every household at zero, including those absent from the claim file.
        totals = {key: [0, 0, 0, 0] for key in groups}
        for claim, key, loss in records:
            paid, retained = settle(loss, d, cap)
            detail.append((claim, key, d, loss, paid, retained))
            t = totals[key]
            t[0] += 1
            t[1] += loss
            t[2] += paid
            t[3] += retained
        for key, group in groups.items():
            annual.append((key, group, d, *totals[key]))
    return detail, annual
