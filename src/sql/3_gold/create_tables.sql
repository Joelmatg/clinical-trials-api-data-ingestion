-- Create gold schema for business-ready analytical data
CREATE SCHEMA IF NOT EXISTS gold;

-- Create fact table for condition metrics
CREATE TABLE IF NOT EXISTS gold.fact_conditions (
    condition VARCHAR PRIMARY KEY,

    -- Overall metrics
    total_studies INTEGER,
    studies_with_dates INTEGER,

    -- Average study length (in days) - all studies
    avg_study_length_days INTEGER,
    median_study_length_days INTEGER,

    -- Average study length - ACTUAL dates only
    avg_study_length_actual_days INTEGER,
    studies_with_actual_dates INTEGER,

    -- Min/Max study lengths
    min_study_length_days INTEGER,
    max_study_length_days INTEGER,

    -- Metadata
    _updated_at TIMESTAMP
);