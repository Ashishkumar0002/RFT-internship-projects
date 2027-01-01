"""Filter a CSV by an exact value in a named column, without changing the input."""
import argparse
import csv
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(description="Filter a CSV by one exact column value.")
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("--column", required=True, help="Exact column name")
    parser.add_argument("--equals", required=True, help="Exact value to keep")
    args = parser.parse_args()

    try:
        with args.csv_path.open(encoding="utf-8-sig", newline="") as source:
            reader = csv.reader(source)
            header = next(reader, None)
            if not header or any(not name.strip() for name in header):
                raise ValueError("Input CSV requires a nonempty header.")
            if len(set(header)) != len(header):
                raise ValueError("Input CSV has duplicate column names.")
            if args.column not in header:
                raise ValueError(f"Column {args.column!r} not found.")
            index = header.index(args.column)
            selected = []
            for row in reader:
                if len(row) != len(header):
                    raise ValueError(f"Malformed row at line {reader.line_num}.")
                if row[index] == args.equals:
                    selected.append(row)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(f"Cannot filter CSV: {exc}")

    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(selected)


if __name__ == "__main__":
    main()
