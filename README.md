# RFT Internship Python Exercises

A collection of Python data analysis and programming exercises.

## Reproducible setup

Use Python **3.12** (the tested version) and a virtual environment. From a safe checkout or code-only copy of the repository:

```sh
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -s tests -p "test_*.py" -v
```

The pinned dependencies support the revised analysis exercises and tests. The tests generate their own synthetic fixtures and use a noninteractive plot backend. Do not run analysis on existing tracked datasets until you have independently verified that those datasets are synthetic/anonymized and safe to use. Keep real names, grades, customer or expense records private; never publish them as exercise fixtures. Other legacy exercises have not all been runtime-verified.

## Running the revised exercises

From the repository root, paths with spaces need quotes. Use only your own approved synthetic CSVs.

```sh
python "Data Filtering tool/day9.py" synthetic.csv --column category --equals active
python "Open dataset Capstone Project/day20.py" synthetic_sales.csv
python "Stock-Time series analysis/Day19.py" synthetic_stock.csv
python "movie Dataset Analysis/day18.py" synthetic_movies.csv
python "Distribution Analysis/day13.py"
python "Log Analyzer Day 4/day4.py"
python "Simple log analyzer/day10.py"
```

- Filter: first row contains unique column names; prints selected rows as CSV and never overwrites the input.
- Capstone: needs DATE, PRODUCT, REGION, SALES; reports computed daily totals and a first-to-last comparison, not a forecast.
- Stock: needs a header followed by date and finite numeric price; reports price range, not return volatility.
- Movie: needs a header followed by movie, rating, genre, revenue; an optional input path avoids the existing unverified dataset.
- Distribution: the included `students.synthetic.csv` contains fictional labels and marks. Optional CSV input: name and three numeric marks.
- Log analyzers: run the embedded synthetic example; only the leading severity field is counted.

## Project index

For the legacy exercises below, inspect the script for its input requirements and use synthetic fixtures before executing from its own folder. The entrypoint paths are listed exactly as tracked. Windows checkout has not been verified; the separately named Day 4 and Day 10 log directories avoid their original case-only collision.

| Exercise | Python entrypoint |
| --- | --- |
| Category Breakdown | `Category Breakdown /day14.py` |
| Complete Sales Data EDA | `Complete Sales Data EDA /day16.py` |
| Customer segmentation analysis | `Customer segmentation analysis/day17.py` |
| Data Cleaner | `Data Cleaner/Day1.py` |
| Data Filtering tool | `Data Filtering tool/day9.py` |
| Dictionary-Based Phonebook | `Dictionary-Based Phonebook/Day3.py` |
| Distribution Analysis | `Distribution Analysis/day13.py` |
| Employee Salary Insights | `Employee Salary Insights/day8.py` |
| Open dataset Capstone Project | `Open dataset Capstone Project/day20.py` |
| Sale Data Analyzer | `Sale Data Analyzer/day6.py` |
| Sale trend Visualization | `Sale trend Visualization/day11.py` |
| Simple log analyzer | `Simple log analyzer/day10.py` |
| Stock-Time series analysis | `Stock-Time series analysis/Day19.py` |
| Student Performance Dashboard | `Student Performance Dashboard/Day12.py` |
| Student Performance Dashboards | `Student Performance Dashboards/day7.py` |
| Student Score Analyzer | `Student Score Analyzer/day2.py` |
| basic CSV Rander | `basic CSV Rander/Day5.py` |
| mini eda dashboar | `mini eda dashboar/day15.py` |
| movie Dataset Analysis | `movie Dataset Analysis/day18.py` |
| Log Analyzer Day 4 | `Log Analyzer Day 4/day4.py` |
