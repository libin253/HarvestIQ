from pathlib import Path
import pandas as pd

UNIT_TO_QTL = {"qtl": 1.0, "kg": 0.01, "bags": 0.5}
PURCHASE_TYPES = {"pur", "purchase", "kharid"}


def standardize_and_anonymize(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = df.copy()

    # 1. Standardize quantity to Quintals
    norm_unit = df["UNIT"].str.strip().str.lower()
    if not norm_unit.isin(UNIT_TO_QTL).all():
        unknown = set(norm_unit.unique()) - set(UNIT_TO_QTL)
        raise ValueError(f"Unmapped units: {unknown}")

    df["qty_qtl"] = pd.to_numeric(df["QTY"]) * norm_unit.map(UNIT_TO_QTL)
    df["unit_std"] = "Qtl"

    # 2. Assign sequential farmer codes (F001, F002...) on purchase rows
    is_purchase = df["TYPE"].str.strip().str.lower().isin(PURCHASE_TYPES)
    farmer_key = (
        df.loc[is_purchase, "PARTY_NAME"].str.strip().str.lower()
        + "|"
        + df.loc[is_purchase, "VILLAGE"].fillna("").str.strip().str.lower()
    )

    unique_keys = sorted(farmer_key.unique())
    key_to_code = {k: f"F{i:03d}" for i, k in enumerate(unique_keys, start=1)}

    df["farmer_id"] = pd.NA
    df.loc[is_purchase, "farmer_id"] = farmer_key.map(key_to_code)

    # Local-only lookup (must stay in .gitignore)
    farmer_lookup = pd.DataFrame(
        {"farmer_id": list(key_to_code.values()), "raw_key": list(key_to_code.keys())}
    )

    # 3. Strip all farmer PII from clean output
    df.loc[is_purchase, ["PARTY_NAME", "MOBILE", "VILLAGE", "PARTY_CODE"]] = pd.NA
    return df, farmer_lookup


if __name__ == "__main__":
    raw_dir = Path("data/raw")
    clean_dir = Path("data/clean")
    clean_dir.mkdir(parents=True, exist_ok=True)

    csv_files = sorted(raw_dir.glob("YCS_ledger_*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {raw_dir.resolve()}")

    raw_df = pd.concat([pd.read_csv(f, dtype=str) for f in csv_files], ignore_index=True)
    clean_df, lookup_df = standardize_and_anonymize(raw_df)

    # Save clean data (safe for pipeline) and local-only lookup (keep in .gitignore)
    clean_df.to_parquet(clean_dir / "transactions_clean.parquet", index=False)
    lookup_df.to_csv(raw_dir / "farmer_lookup_DO_NOT_COMMIT.csv", index=False)

    print(f"Processed {len(clean_df)} rows. Unique farmers coded: {len(lookup_df)}")
