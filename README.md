# Stock Audit

Compare warehouse records with a physical count using Python and SQLite.
The report lists only discrepancies, sorted by product code. All sample data is fictional.

## Run the example

Python 3.8+ with SQLite is sufficient. Run these commands in the project folder.

```sh
python audit.py ledger.csv count.csv
python -m unittest -v
```

| SKU | Expected | Actual | Delta | Status |
| --- | ---: | ---: | ---: | --- |
| BOLT-08 | 40 | 38 | -2 | shortage |
| HEX-04 | — | 7 | — | unlisted |
| NUT-08 | 0 | — | — | not_counted |
| WASHER-08 | 120 | 125 | +5 | surplus |

Why does NUT-08 appear? The ledger says zero, but nobody recorded a count.
Treating the missing row as zero would hide an unfinished check.
DRILL-02 is absent from the report because both files record five units.

## Input contract

Use UTF-8 CSV files with the header `sku,quantity`. SKUs are case-sensitive
and unique after trimming surrounding whitespace. Quantities must contain
1–18 ASCII digits. Invalid rows stop the run before any report is printed.

## Design

1. [Python](audit.py) validates each file and inserts records with bound parameters.
2. [SQL](audit.sql) combines the two sets of keys with UNION and joins both tables.
3. SQLite's `IS NOT` comparison preserves missing values. Delta is actual minus expected.
4. [Tests](test_audit.py) cover missing records, signed differences, quoted SKUs,
   malformed input and command-line behavior.

Use `python audit.py ledger.csv count.csv --check` in a script. Exit code 0 means
the counts agree, 1 signals discrepancies and 2 indicates invalid input.
Without `--check`, a successful report exits with 0 even when differences exist.

The database and output rows are held in memory. This example assumes a single
warehouse and one count per product. Combine shelf-level counts before importing.

## Türkçe

Araç, kayıtlı stok miktarıyla fiziksel sayımı ürün koduna göre karşılaştırır.
Eksik sayım ile sıfır miktarı ayrı değerlendirir. Örneği denemek için
`count.csv` dosyasına `NUT-08,0` satırını ekleyip komutu tekrar çalıştırın.
Ürün artık fark raporunda görünmez.
