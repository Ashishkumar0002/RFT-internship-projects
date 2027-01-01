import argparse
import csv
from pathlib import Path
from statistics import mean, median

import seaborn as sns
import matplotlib.pyplot as plt


# ---------- READ CSV ----------
def read_csv(file):
    data = []
    with open(file, "r", encoding="utf-8", newline="") as f:
        rows = csv.reader(f)
        next(rows, None)  # Skip the header, including for an empty file.
        for row in rows:
            if len(row) != 4:
                raise ValueError(f"Expected four columns on line {rows.line_num}")
            _, m, s, e = row
            avg = (int(m) + int(s) + int(e)) / 3
            data.append(avg)
    if not data:
        raise ValueError("The input CSV contains no student rows.")
    return data


def main():
    parser = argparse.ArgumentParser(description="Analyze the distribution of marks.")
    parser.add_argument("csv_path", nargs="?", type=Path,
                        default=Path(__file__).resolve().parent / "students.synthetic.csv",
                        help="CSV file with four columns: name and three marks (default: synthetic example)")
    args = parser.parse_args()
    if not args.csv_path.is_file():
        parser.error(f"Student CSV not found: {args.csv_path}")

    try:
        marks = read_csv(args.csv_path)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(f"Cannot read marks: {exc}")

    # Correct for even and odd sample sizes, unlike selecting the middle index.
    mean_value = mean(marks)
    median_value = median(marks)
    print("Mean:", round(mean_value, 2))
    print("Median:", round(median_value, 2))

    # Mean versus median is a heuristic, not a formal measure of skewness.
    if mean_value > median_value:
        print("Mean/median heuristic: right-skew indication")
    elif mean_value < median_value:
        print("Mean/median heuristic: left-skew indication")
    else:
        print("Mean/median heuristic: equal values (not proof of symmetry)")

    sns.histplot(marks, kde=True)
    plt.title("Distribution of Student Average Marks")
    plt.xlabel("Average Marks")
    plt.ylabel("Frequency")
    plt.show()


if __name__ == "__main__":
    main()
