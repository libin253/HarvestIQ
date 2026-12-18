import pandas as pd
import src.loader as loader


def test_complete_loading_pipeline(tmp_path, monkeypatch):

    # Create temporary folders
    raw_dir = tmp_path / "raw"
    data_dir = tmp_path / "data" / "loaded"
    docs_dir = tmp_path / "docs"

    raw_dir.mkdir()

    # Use temporary folders instead of real client data
    monkeypatch.setattr(loader, "RAW_DIR", raw_dir)
    monkeypatch.setattr(loader, "DATA_DIR", data_dir)
    monkeypatch.setattr(loader, "DOCS_DIR", docs_dir)
    monkeypatch.setattr(loader, "EXPECTED_FILES", 2)
    monkeypatch.setattr(loader, "EXPECTED_ROWS", 3)

    # Create two sample CSV files
    pd.DataFrame({
        "TXN_NO": ["T001", "T002"],
        "QTY": ["10", "20"]
    }).to_csv(raw_dir / "month1.csv", index=False)

    pd.DataFrame({
        "TXN_NO": ["T003"],
        "QTY": ["30"]
    }).to_csv(raw_dir / "month2.csv", index=False)

    # Test the complete loading process
    files = loader.check_input_files()

    report = loader.create_file_report(files)
    loader.validate_total_rows(report)

    combined_df = loader.combine_csv_files(files)

    loader.save_file_report(report)
    loader.save_parquet(combined_df)
    loader.load_into_duckdb()

    # Verify the results
    assert len(combined_df) == 3
    assert (data_dir / "ycs_ledger.parquet").exists()
    assert (docs_dir / "file_report.csv").exists()
    assert (data_dir / "ycs.duckdb").exists()