# Contractor spending ledger

This project is a budget analytics tool for a defense contractor. It keeps a transaction ledger of spending and reports which charges look wasteful.

Each row is a CSV record with a date, vendor, category, amount, description, and a flag for whether the charge is necessary. The sample data is synthetic and includes duplicate software licenses, unused subscriptions, and vendors priced well above peers in the same category.

A Python script, `report.py`, loads that file, flags those line items with a reason, and prints totals for the full ledger and for the flagged spend. The data and the report are versioned with git.
