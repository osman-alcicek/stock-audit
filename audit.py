"""Compare a stock ledger and a physical count, keyed by SKU."""
import argparse
import csv
import sqlite3
import sys
from contextlib import closing
from pathlib import Path


def read_stock(path):
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        if next(rows, None) != ["sku", "quantity"]:
            raise ValueError(f"{path}: expected sku,quantity")
        for row in rows:
            location = f"{path}:{rows.line_num}"
            if len(row) != 2:
                raise ValueError(f"{location}: expected two fields")
            sku, value = map(str.strip, row)
            if not sku or sku in seen:
                raise ValueError(f"{location}: empty or duplicate SKU {sku!r}")
            if not value.isascii() or not value.isdecimal() or len(value) > 18:
                raise ValueError(f"{location}: expected 1 to 18 digits")
            seen.add(sku)
            yield sku, int(value)


def compare(ledger, count):
    with closing(sqlite3.connect(":memory:")) as db:
        for table, path in [("ledger", ledger), ("counted", count)]:
            db.execute(f"CREATE TABLE {table} (sku TEXT PRIMARY KEY, qty INTEGER NOT NULL)")
            db.executemany(f"INSERT INTO {table} VALUES (?, ?)", read_stock(path))
        sql = Path(__file__).with_name("audit.sql").read_text(encoding="utf-8")
        return db.execute(sql).fetchall()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("count", type=Path)
    parser.add_argument("--check", action="store_true", help="exit 1 on differences")
    args = parser.parse_args()
    try:
        rows = compare(args.ledger, args.count)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["sku", "expected", "actual", "delta", "status"])
    writer.writerows(rows)
    return int(args.check and bool(rows))


if __name__ == "__main__":
    sys.exit(main())
