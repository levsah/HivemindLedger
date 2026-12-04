# Hivemind ledger

A small data-engineering sample for a Shield AI data role. It keeps a versioned ledger of a fictional defense contractor's spending, marks which charges are necessary, and prints the waste a reviewer should cut first.

The input is one CSV with a fixed schema: date, vendor, category, amount, description, and an is_necessary flag. `report.py` loads that file, flags duplicate software licenses, unused subscriptions, charges already marked unnecessary, and vendors that cost far more than peers in the same category, then ranks those line items by dollars.

The rows are synthetic. The point is a repeatable report: same file in, same cuts out.
