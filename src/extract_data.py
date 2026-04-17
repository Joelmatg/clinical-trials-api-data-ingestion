import argparse
from pipeline.api import fetch_studies, save_raw_data
from pipeline.bronze import run_bronze_transformation
from pipeline.silver import run_silver_transformation
from pipeline.gold import run_gold_transformation
from pipeline.quality import run_data_quality_checks


def run_pipeline(start_date="2020-01-01", end_date=None, max_pages=10):
    """
    Run the full data pipeline.

    Args:
        start_date: Start date in YYYY-MM-DD format (default: 2020-01-01)
        end_date: End date in YYYY-MM-DD format (default: None for all data)
        max_pages: Maximum number of pages to fetch from API (default: 10)
    """
    print(f"Running pipeline with start_date={start_date}, end_date={end_date}, max_pages={max_pages}")

    studies = fetch_studies(
        page_size=1000,
        max_pages=max_pages,
        start_date=start_date,
        end_date=end_date
    )

    raw_path = save_raw_data(studies)
    run_bronze_transformation(raw_path)
    run_silver_transformation()
    run_gold_transformation()

    print(f"✓ Pipeline complete! Loaded {len(studies)} studies")

    # Run data quality checks
    run_data_quality_checks()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument("--start-date", type=str, default="2020-01-01",
                        help="Start date YYYY-MM-DD (default: 2020-01-01)")
    parser.add_argument("--end-date", type=str, default=None, help="End date YYYY-MM-DD (default: None)")
    parser.add_argument("--max-pages", type=int, default=10, help="Max pages to fetch (default: 10)")

    args = parser.parse_args()

    run_pipeline(
        start_date=args.start_date,
        end_date=args.end_date,
        max_pages=args.max_pages
    )