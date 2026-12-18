from src.loader import (
    check_input_files,
    create_file_report,
    save_file_report,
    validate_total_rows,
    combine_csv_files,
    save_parquet,
    load_into_duckdb
)


def main():
    print("Starting HarvestIQ data pipeline...")

    # Step 1: Check the 12 CSV files
    files = check_input_files()

    # Step 2: Create file report
    report = create_file_report(files)
    save_file_report(report)

    # Step 3: Validate total rows
    validate_total_rows(report)

    # Step 4: Combine all CSV files
    combined_df = combine_csv_files(files)

    # Step 5: Save combined data as Parquet
    save_parquet(combined_df)

    # Step 6: Load data into DuckDB
    load_into_duckdb()

    print("HarvestIQ data pipeline completed successfully!")


if __name__ == "__main__":
    main()