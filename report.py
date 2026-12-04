"""Flag the spending a reviewer should cut first."""

import csv
import statistics
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_LEDGER = ROOT / "data" / "transactions.csv"
OVERPRICE_RATIO = 3.0


@dataclass
class Transaction:
    date: str
    vendor: str
    category: str
    amount: float
    description: str
    is_necessary: bool


def load_transactions(path: Path) -> list[Transaction]:
    with path.open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    transactions: list[Transaction] = []
    for row in rows:
        flag = row["is_necessary"].strip().lower()
        if flag not in {"true", "false"}:
            raise ValueError(f"is_necessary must be true or false, got {flag!r}")
        transactions.append(
            Transaction(
                date=row["date"].strip(),
                vendor=row["vendor"].strip(),
                category=row["category"].strip(),
                amount=float(row["amount"]),
                description=row["description"].strip(),
                is_necessary=flag == "true",
            )
        )
    return transactions


def _reasons(transactions: list[Transaction]) -> dict[int, list[str]]:
    software_seen: dict[str, int] = {}
    duplicate_indexes: set[int] = set()
    necessary_by_category: dict[str, list[float]] = {}
    for index, item in enumerate(transactions):
        if item.category == "Software":
            if item.vendor in software_seen:
                duplicate_indexes.add(index)
            else:
                software_seen[item.vendor] = index
        if item.is_necessary:
            necessary_by_category.setdefault(item.category, []).append(item.amount)

    medians = {
        category: statistics.median(amounts)
        for category, amounts in necessary_by_category.items()
        if amounts
    }

    found: dict[int, list[str]] = {}
    for index, item in enumerate(transactions):
        reasons: list[str] = []
        if not item.is_necessary:
            reasons.append("Marked not necessary")
        if index in duplicate_indexes:
            reasons.append("Duplicate software license from the same vendor")
        if item.category == "Subscription" and not item.is_necessary:
            reasons.append("Unused subscription")
        typical = medians.get(item.category)
        if (
            typical
            and typical > 0
            and item.amount > OVERPRICE_RATIO * typical
            and not item.is_necessary
        ):
            reasons.append(
                f"Overpriced versus other {item.category} charges "
                f"(median necessary spend is ${typical:,.0f})"
            )
        if reasons:
            found[index] = reasons
    return found


def report(transactions: list[Transaction]) -> str:
    flagged = _reasons(transactions)
    ranked = sorted(flagged, key=lambda index: transactions[index].amount, reverse=True)
    total = sum(item.amount for item in transactions)
    waste = sum(transactions[index].amount for index in ranked)
    lines = [
        f"Reviewed {len(transactions)} transactions totaling ${total:,.2f}.",
        f"Flagged {len(ranked)} line items totaling ${waste:,.2f}.",
        "",
    ]
    for rank, index in enumerate(ranked, start=1):
        item = transactions[index]
        lines.append(
            f"{rank}. ${item.amount:,.2f}  {item.vendor}  {item.date}  {item.category}"
        )
        lines.append(f"   {item.description}")
        lines.append("   " + "; ".join(flagged[index]))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    print(report(load_transactions(DEFAULT_LEDGER)), end="")


if __name__ == "__main__":
    main()
