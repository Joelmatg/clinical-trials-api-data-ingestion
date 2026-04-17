-- Simple data quality checks after pipeline runs

-- Check 1: No null nct_ids in silver
SELECT 
    'null_nct_ids' AS check_name,
    COUNT(*) AS failure_count,
    CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END AS status
FROM silver.clinical_trials 
WHERE nct_id IS NULL

UNION ALL

-- Check 2: Dates are valid in silver
SELECT 
    'invalid_dates' AS check_name,
    COUNT(*) AS failure_count,
    CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END AS status
FROM silver.clinical_trials 
WHERE start_date IS NOT NULL 
AND CAST(start_date AS VARCHAR) NOT LIKE '____-__-__'

UNION ALL

-- Check 3: No negative study lengths in gold
SELECT 
    'negative_study_lengths' AS check_name,
    COUNT(*) AS failure_count,
    CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END AS status
FROM gold.fact_conditions 
WHERE avg_study_length_days < 0

UNION ALL

-- Check 4: Gold has data
SELECT 
    'gold_has_data' AS check_name,
    CASE WHEN COUNT(*) = 0 THEN 1 ELSE 0 END AS failure_count,
    CASE WHEN COUNT(*) > 0 THEN 'PASS' ELSE 'FAIL' END AS status
FROM gold.fact_conditions;