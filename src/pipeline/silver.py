import duckdb
import os
from config.utils import load_sql
from config.constants import DUCKDB_PATH


def run_silver_transformation():
    os.makedirs(os.path.dirname(DUCKDB_PATH), exist_ok=True)

    print("Starting silver layer transformation...")
    con = duckdb.connect(DUCKDB_PATH)

    try:
        # 1. Create silver schema and tables
        create_tables_sql = load_sql("src/sql/2_silver/create_tables.sql")
        con.execute(create_tables_sql)
        print("✓ Silver schema and tables created")

        # 2. Insert data into silver.clinical_trials
        insert_clinical_trials_sql = load_sql("src/sql/2_silver/insert_clinical_trials.sql")
        con.execute(insert_clinical_trials_sql)

        studies_count = con.execute("SELECT COUNT(*) FROM silver.clinical_trials").fetchone()[0]
        print(f"✓ Inserted {studies_count} records into silver.clinical_trials")

        # 3. Insert data into silver.study_conditions
        insert_study_conditions_sql = load_sql("src/sql/2_silver/insert_study_conditions.sql")
        con.execute(insert_study_conditions_sql)

        conditions_count = con.execute("SELECT COUNT(*) FROM silver.study_conditions").fetchone()[0]
        print(f"✓ Inserted {conditions_count} records into silver.study_conditions")

        print(f"✓ Silver layer transformation complete: {DUCKDB_PATH}")

    finally:
        con.close()


if __name__ == "__main__":
    run_silver_transformation()