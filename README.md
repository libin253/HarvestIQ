# HarvestIQ – Data Loading Pipeline

## Overview

This project contains the data ingestion and loading pipeline for HarvestIQ.

The pipeline reads monthly CSV files, validates file counts and total records, combines the data, stores it in Parquet format, and loads it into DuckDB.

## Technology Stack

- Python 3.11+
- Pandas
- DuckDB
- PyArrow
- Pandera
- Pytest

## Project Structure

```text
HarvestIQ/
├── raw/                 # Original CSV files (local only)
├── data/
│   └── loaded/          # Parquet and DuckDB outputs (local only)
├── docs/                # Local file reports
├── src/
│   ├── __init__.py
│   ├── loader.py
│   └── pipeline.py
├── tests/
│   └── test_loader.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Setup

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the Pipeline

Place the required monthly CSV files inside the local `raw/` folder.

Run:

```bash
python -m src.pipeline
```

The pipeline generates:

- A CSV file report in `docs/`
- A combined Parquet file in `data/loaded/`
- A DuckDB database in `data/loaded/`

## Run Tests

```bash
python -m pytest tests/ -v
```

## Data Privacy

Original client CSV files and generated datasets must remain local and must not be committed or pushed to GitHub without explicit authorization.

## Current Responsibilities

- Verify input files.
- Preserve original raw values during ingestion.
- Combine monthly CSV files.
- Generate Parquet output.
- Load records into DuckDB.
- Test the loading pipeline.