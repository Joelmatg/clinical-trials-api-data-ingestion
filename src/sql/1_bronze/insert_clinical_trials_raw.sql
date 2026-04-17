-- Insert data from parquet into 1_bronze table
INSERT INTO bronze.clinical_trials_raw
SELECT * FROM read_parquet(?)