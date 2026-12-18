
from pathlib import Path
import pandas as pd
import hashlib


PROJECT_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = PROJECT_DIR / "raw"
DATA_DIR = PROJECT_DIR / "data" / "loaded"
DOCS_DIR = PROJECT_DIR / "docs"


EXPECTED_FILES = 12
EXPECTED_ROWS = 2481



def calculate_sha256(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()



def read_csv_as_text(file_path):
    df = pd.read_csv(
        file_path,
        dtype="string",
        keep_default_na=False,
        na_filter=False,
        skip_blank_lines=False,
        encoding="utf-8-sig",
        on_bad_lines="error"
    )

    return df

def check_input_files():
    files = sorted(RAW_DIR.glob("*.csv"))

    if len(files) != EXPECTED_FILES:
        raise ValueError(
            f"Expected {EXPECTED_FILES} CSV files, but found {len(files)}"
        )

    print(f"Found all {len(files)} CSV files.")

    return files

def create_file_report(files):
    report = []

    for file_path in files:
        df = read_csv_as_text(file_path)

        report.append({
            "file_name": file_path.name,
            "row_count": len(df),
            "sha256": calculate_sha256(file_path)
        })

    return pd.DataFrame(report)

def save_file_report(report):
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    report_path = DOCS_DIR / "file_report.csv"

    report.to_csv(report_path, index=False)

    print(f"File report saved: {report_path}")
def validate_total_rows(report):
    total_rows = report["row_count"].sum()

    print(f"Total rows found: {total_rows}")
    print(f"Expected rows: {EXPECTED_ROWS}")

    if total_rows != EXPECTED_ROWS:
        raise ValueError(
            f"Row count mismatch! Expected {EXPECTED_ROWS}, found {total_rows}"
        )

    print("Row count validation successful!")
def combine_csv_files(files):
    dataframes = []

    for file_path in files:
        df = read_csv_as_text(file_path)
        dataframes.append(df)

    combined_df = pd.concat(dataframes, ignore_index=True)

    print(f"Combined dataset rows: {len(combined_df)}")

    return combined_df
def save_parquet(combined_df):
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    parquet_path = DATA_DIR / "ycs_ledger.parquet"

    combined_df.to_parquet(parquet_path, index=False)

    print(f"Parquet file saved: {parquet_path}")
def load_into_duckdb():
    import duckdb

    parquet_path = DATA_DIR / "ycs_ledger.parquet"
    database_path = DATA_DIR / "ycs.duckdb"

    con = duckdb.connect(str(database_path))

    con.execute("""
        CREATE OR REPLACE TABLE ycs_ledger AS
        SELECT * FROM read_parquet(?)
    """, [str(parquet_path)])

    result = con.execute(
        "SELECT COUNT(*) FROM ycs_ledger"
    ).fetchone()[0]

    print(f"Rows loaded into DuckDB: {result}")

    con.close()