-- Create 2_silver schema for cleaned analytical data
CREATE SCHEMA IF NOT EXISTS silver;

-- Create cleaned clinical trials table
CREATE TABLE IF NOT EXISTS silver.clinical_trials (
    nct_id VARCHAR PRIMARY KEY,
    brief_title VARCHAR,
    official_title VARCHAR,
    overall_status VARCHAR,
    start_date DATE,
    start_date_type VARCHAR,
    completion_date DATE,
    completion_date_type VARCHAR,
    conditions VARCHAR[],
    _ts_ingestion_utc TIMESTAMP
);

-- Create study conditions table (normalized)
CREATE TABLE IF NOT EXISTS silver.study_conditions (
    nct_id VARCHAR,
    condition VARCHAR,
    PRIMARY KEY (nct_id, condition)
);