-- Transform and insert data from 1_bronze to 2_silver.clinical_trials
INSERT OR REPLACE INTO silver.clinical_trials
SELECT
    nct_id,
    brief_title,
    official_title,
    overall_status,

    -- normalize start_date
    CASE
        WHEN length(start_date) = 7 THEN CAST(start_date || '-01' AS DATE)
        WHEN length(start_date) = 10 THEN CAST(start_date AS DATE)
        ELSE NULL
    END AS start_date,

    CASE
        WHEN start_date IS NULL THEN 'MISSING'
        ELSE COALESCE(start_date_type, 'UNKNOWN')
    END AS start_date_type,

    -- normalize completion_date
    CASE
        WHEN length(completion_date) = 7 THEN CAST(completion_date || '-01' AS DATE)
        WHEN length(completion_date) = 10 THEN CAST(completion_date AS DATE)
        ELSE NULL
    END AS completion_date,

    CASE
        WHEN completion_date IS NULL THEN 'MISSING'
        ELSE COALESCE(completion_date_type, 'UNKNOWN')
    END AS completion_date_type,

    conditions,
    _ts_ingestion_utc

FROM bronze.clinical_trials_raw;