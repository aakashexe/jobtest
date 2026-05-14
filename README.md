# CSV Comparison Tool

This tool compares two CSV files, identifies differences based on primary keys, and stores results in a DuckDB database.

## Features

- Compare two CSVs by joining on user-specified primary keys
- Exclude timestamp columns from comparison
- Identify orphans (in first CSV, not in second), additions (in second, not in first), mismatches (same PK, different values)
- Store results in persistent DuckDB database
- Export reports to CSV
- Generate statistics and graphs
- Performance optimized for large datasets (tested with 1500 columns and 1M rows)

## Installation

1. Install dependencies: `pip install -r requirements.txt`

## Configuration

Create a config.yaml file:

```yaml
csv1: path/to/first.csv
csv2: path/to/second.csv
primary_key: col1,col2
exclude_columns: timestamp,updated_at
db_path: comparison.db

# Performance settings
performance:
  memory_limit: 8GB  # Adjust based on system RAM
  threads: 8         # Number of CPU threads to use
```

## Usage

1. Configure config.yaml
2. Run: `python main.py --config config.yaml`

## Performance

The tool is designed to handle large datasets efficiently:
- Uses DuckDB's columnar storage and query optimization
- Configurable memory limits to prevent OOM
- Parallel processing with multiple threads
- Indexes on primary keys for fast joins
- Persistent database stores data on disk, reducing memory usage

For datasets with 1500+ columns and 1M+ rows, ensure sufficient RAM (e.g., 8-16GB) and adjust memory_limit accordingly.

## Outputs

- `orphans.csv`: Rows in first CSV not in second
- `additions.csv`: Rows in second CSV not in first
- `mismatches.csv`: Rows with same PK but different values
- `mismatches_side_by_side.csv`: Side-by-side view of mismatches
- `differences_bar.png`: Bar chart of difference counts
- `match_rate_pie.png`: Pie chart of match rate
- `comparison.db`: DuckDB database with all tables

## Improvements

- Performance: Uses DuckDB for fast queries, added indexing on primary keys
- Clean side-by-side: Mismatches show both versions clearly
- Graphs: Visual statistics for differences and match rates