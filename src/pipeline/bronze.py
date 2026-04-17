import pandas as pd
import json
import os
import duckdb
from datetime import datetime
from config.utils import load_sql
from config.constants import DUCKDB_PATH, BRONZE_PARQUET_PATH


def load_raw_json(file_path):
    print(f"Loading raw data from {file_path}")
    with open(file_path, "r") as f:
        data = json.load(f)
    return data


def normalize_studies(raw_data):
    records = []

    for study in raw_data:
        protocol = study.get("protocolSection", {})
        identification = protocol.get("identificationModule", {})
        status = protocol.get("statusModule", {})
        conditions = protocol.get("conditionsModule", {})

        start_struct = status.get("startDateStruct", {})
        completion_struct = status.get("completionDateStruct", {})

        record = {
            "nct_id": identification.get("nctId"),
            "brief_title": identification.get("briefTitle"),
            "official_title": identification.get("officialTitle"),
            "overall_status": status.get("overallStatus"),
            "start_date": start_struct.get("date"),
            "start_date_type": start_struct.get("type"),
            "completion_date": completion_struct.get("date"),
            "completion_date_type": completion_struct.get("type"),
            "conditions": conditions.get("conditions") or [],
            "_ts_ingestion_utc": datetime.utcnow(),
        }

        records.append(record)

    df = pd.DataFrame(records)
    df = df.convert_dtypes()

    return df


def save_parquet(df, output_path=BRONZE_PARQUET_PATH):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_parquet(output_path, index=False)
    print(f"Saved bronze parquet to {output_path}")


def ingest_to_bronze_table(parquet_path=BRONZE_PARQUET_PATH):
    """Load data from parquet into bronze.clinical_trials_raw table"""
    print("Connecting to DuckDB and ingesting to bronze schema...")

    con = duckdb.connect(DUCKDB_PATH)

    try:
        # Create bronze schema and table
        create_tables_sql = load_sql("src/sql/1_bronze/create_tables.sql")
        con.execute(create_tables_sql)
        print("✓ Bronze schema and table created")

        # Insert data from parquet
        insert_sql = load_sql("src/sql/1_bronze/insert_clinical_trials_raw.sql")
        con.execute(insert_sql, [parquet_path])

        row_count = con.execute("SELECT COUNT(*) FROM bronze.clinical_trials_raw").fetchone()[0]
        print(f"✓ Inserted {row_count} records into bronze.clinical_trials_raw")

    finally:
        con.close()


def run_bronze_transformation(raw_file_path):
    raw_data = load_raw_json(raw_file_path)
    df = normalize_studies(raw_data)
    save_parquet(df)
    ingest_to_bronze_table()


if __name__ == "__main__":
    # Example manual run
    run_bronze_transformation("data/raw/latest.json")