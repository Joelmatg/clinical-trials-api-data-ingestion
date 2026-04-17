-- Explode conditions into normalized table
INSERT OR REPLACE INTO silver.study_conditions
SELECT
    nct_id,
    UNNEST(conditions) AS condition
FROM bronze.clinical_trials_raw
WHERE conditions IS NOT NULL AND len(conditions) > 0;