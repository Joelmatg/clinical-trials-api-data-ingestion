-- Create 1_bronze schema for raw ingested data
CREATE SCHEMA IF NOT EXISTS bronze;

-- Create 1_bronze table for raw clinical trials data
CREATE TABLE IF NOT EXISTS bronze.clinical_trials_raw (
    nct_id VARCHAR,
    brief_title VARCHAR,
    official_title VARCHAR,
    overall_status VARCHAR,
    start_date VARCHAR,
    start_date_type VARCHAR,
    completion_date VARCHAR,
    completion_date_type VARCHAR,
    conditions VARCHAR[],
    _ts_ingestion_utc TIMESTAMP
);