import duckdb
import os
from config.utils import load_sql
from config.constants import DUCKDB_PATH


def run_gold_transformation():
    os.makedirs(os.path.dirname(DUCKDB_PATH), exist_ok=True)

    print("Starting gold layer transformation...")
    con = duckdb.connect(DUCKDB_PATH)

    try:
        # 1. Create gold schema and tables
        create_tables_sql = load_sql("src/sql/3_gold/create_tables.sql")
        con.execute(create_tables_sql)
        print("✓ Gold schema and tables created")

        # 2. Insert metrics into gold.fact_conditions
        insert_fact_sql = load_sql("src/sql/3_gold/insert_fact_conditions.sql")
        con.execute(insert_fact_sql)

        fact_count = con.execute("SELECT COUNT(*) FROM gold.fact_conditions").fetchone()[0]
        print(f"✓ Calculated metrics for {fact_count} conditions in gold.fact_conditions")

        print(f"✓ Gold layer transformation complete: {DUCKDB_PATH}")

    finally:
        con.close()


if __name__ == "__main__":
    run_gold_transformation()