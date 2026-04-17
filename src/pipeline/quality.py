import duckdb
from config.utils import load_sql
from config.constants import DUCKDB_PATH


def run_data_quality_checks():
    """Run simple data quality checks and print results"""
    print("\n" + "=" * 50)
    print("Running Data Quality Checks")
    print("=" * 50)

    con = duckdb.connect(DUCKDB_PATH, read_only=True)

    try:
        checks_sql = load_sql("src/sql/data_quality/checks.sql")
        results = con.execute(checks_sql).fetchall()

        all_passed = True
        for check_name, failure_count, status in results:
            symbol = "✓" if status == "PASS" else "✗"
            print(f"{symbol} {check_name}: {status} (failures: {failure_count})")
            if status == "FAIL":
                all_passed = False

        print("=" * 50)
        if all_passed:
            print("✅ All quality checks passed!\n")
        else:
            print("⚠️  Some quality checks failed!\n")

        return all_passed

    finally:
        con.close()


if __name__ == "__main__":
    run_data_quality_checks()