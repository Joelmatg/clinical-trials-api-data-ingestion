-- Calculate study metrics by condition
INSERT OR REPLACE INTO gold.fact_conditions
WITH study_durations AS (
    SELECT
        sc.condition,
        ct.nct_id,
        ct.start_date,
        ct.completion_date,
        ct.start_date_type,
        ct.completion_date_type,

        -- Calculate study length in days
        CASE
            WHEN ct.start_date IS NOT NULL AND ct.completion_date IS NOT NULL
            THEN DATE_DIFF('day', ct.start_date, ct.completion_date)
            ELSE NULL
        END AS study_length_days,

        -- Determine if both dates are ACTUAL
        CASE
            WHEN ct.start_date_type = 'ACTUAL' AND ct.completion_date_type = 'ACTUAL'
            THEN 'ACTUAL'
            ELSE 'OTHER'
        END AS date_type_category

    FROM silver.study_conditions sc
    INNER JOIN silver.clinical_trials ct ON sc.nct_id = ct.nct_id
)
SELECT
    condition,

    -- Overall counts
    COUNT(DISTINCT nct_id) AS total_studies,
    COUNT(study_length_days) AS studies_with_dates,

    -- Average study length - all studies (rounded to whole days)
    ROUND(AVG(study_length_days)) AS avg_study_length_days,
    ROUND(MEDIAN(study_length_days)) AS median_study_length_days,

    -- Average study length - ACTUAL dates only (rounded to whole days)
    ROUND(AVG(CASE WHEN date_type_category = 'ACTUAL' THEN study_length_days END)) AS avg_study_length_actual_days,
    COUNT(CASE WHEN date_type_category = 'ACTUAL' THEN 1 END) AS studies_with_actual_dates,

    -- Min/Max lengths
    MIN(study_length_days) AS min_study_length_days,
    MAX(study_length_days) AS max_study_length_days,

    -- Metadata
    CURRENT_TIMESTAMP AS _updated_at

FROM study_durations
WHERE condition IS NOT NULL
GROUP BY condition
HAVING COUNT(study_length_days) > 0  -- Only include conditions with at least one study with dates
;