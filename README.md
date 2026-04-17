# Clinical Trials Data Pipeline

A proof-of-concept data pipeline that extracts clinical trial data from the ClinicalTrials.gov public API and processes it through a medallion architecture (Bronze → Silver → Gold) using DuckDB.

## Architecture

```
┌─────────────────┐
│ ClinicalTrials  │
│   Public API    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Raw JSON      │ ◄── data/raw/
│   (Timestamped) │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────────────────┐
│              BRONZE LAYER                       │
│  bronze.clinical_trials_raw                     │
│  • Raw data ingestion via Parquet               │
│  • Minimal transformation                       │
│  • Preserves original data types                │
└────────┬────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────┐
│              SILVER LAYER                       │
│  silver.clinical_trials                         │
│  • Cleaned and normalized data                  │
│  • Date formatting (YYYY-MM, YYYY-MM-DD → DATE) │
│  • Type standardization (ACTUAL/ESTIMATED)      │
│                                                 │
│  silver.study_conditions                        │
│  • Exploded conditions array                    │
│  • One row per study-condition pair             │
└────────┬────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────┐
│               GOLD LAYER                        │
│  gold.fact_conditions                           │
│  • Aggregated metrics by condition              │
│  • Average study length (all dates)             │
│  • Average study length (ACTUAL dates only)     │
│  • Min/Max study lengths                        │
│  • Study counts and statistics                  │
└───────────────���─────────────────────────────────┘
         │
         ▼
┌─────────────────┐
│  Data Quality   │
│     Checks      │
└─────────────────┘
```

## Project Structure

```
.
├── Dockerfile
├── requirements.txt
├── README.md
├── data/                          # Generated at runtime
│   ├── raw/                       # Raw JSON responses from API
│   ├── bronze/                    # Parquet files
│   └── clinical_trials.duckdb     # DuckDB database (bronze/silver/gold schemas)
└── src/
    ├── extract_data.py            # Main pipeline entry point
    ├── config/
    │   ├── constants.py           # Configuration (paths, API URL)
    │   └── utils.py               # Helper functions (SQL loader)
    ├── pipeline/
    │   ├── api.py                 # API fetching and raw data saving
    │   ├── bronze.py              # Bronze layer ingestion
    │   ├── silver.py              # Silver layer transformations
    │   ├── gold.py                # Gold layer aggregations
    │   └── quality.py             # Data quality checks
    └── sql/
        ├── 1_bronze/              # Bronze SQL scripts
        ├── 2_silver/              # Silver SQL scripts
        ├── 3_gold/                # Gold SQL scripts
        └── data_quality/          # Quality check queries
```

## Design Decisions

### Medallion Architecture: widely used in modern data stacks, good for big volumes of data (such as in healthcare)

- **Bronze**: Preserves raw data exactly as received from the API, enabling reprocessing without re-fetching
- **Silver**: Provides clean, normalized data for analytics without business logic
- **Gold**: Pre-aggregated metrics ready for reporting

### DuckDB

- Very easy to set up for a PoC and works with parquet files
- The Data does not seem to require a Streaming pipeline, the studies have large durations and probably do not need to trigger immediate action

### Parquet

- Flexibility in both schemas (good for APIs) and support in different Data Architectures with good compression
- A healthcare data platform benefits from columnar data a lot, since the amount of Data can grow bigger than most relational databases can handle

## Time Allocation

Total time: ~3-4 hours

### DISCLAIMER: There was heavy use of AI tools, as this is a PoC design with time constraints.

- 0.5h reading the use case and deciding on a basic Architecture, I had an interest on testing DuckDB so it was a quick decision since it seemed perfect for a PoC with an API
- 1h getting to know the API, sampling some data and making the code skeleton
- 1-1.5h scripting and querying
- 1h testing, cleaning code and documenting

### Limitations and Improvements


- **Incremental loading**: not implemented at all, should check the already loaded dates and consider API limitations.
- **Orchestration**: can only be executed manually, would require a workflow management platform such as Airflow.
- **Data Model**: there's just some simple tables, with a Silver dim table and a Gold fact table as a PoC of some possible use cases. In practice, it would require more time to explore the data and define a robust data model depending on the use case.
- **Dates**: every incomplete date is assigned to the 1st of the month, which is a Source limitation.
- **Database**: simple DuckDB local file, actual productive solution depends on Data Platform (Databricks, Snowflake, PostgreSQL...) and would need to adhere to Data Governance practices
- **GDPR / other regulations**: related to the previous point, Health data is subject to very strict regulations and should be handled accordingly.
- **Spark** instead of Pandas for scalability. Panda was used for PoC purposes since it executes in a local environment, and it requires less set up. 
- Related to last point, the mergeschema option would allow for a more flexible Bronze Schema if there's changes in the origin
- **Monitoring, logging, observability**
- **Error handling**: for example, retries in the API depending on the error.
- **Testing**: there's only some basic Data Quality checks


## Quick Start

### Prerequisites

- Docker (recommended)
- OR Python 3.11+ with pip

### Option 1: Docker (Recommended)

```bash
# Build the image
docker build -t clinical-trials-pipeline .

# Run with default parameters (fetches data from 2024-01-01, max 10 pages)
docker run --rm -v $(pwd)/data:/app/data clinical-trials-pipeline

# Run with custom parameters
docker run --rm -v $(pwd)/data:/app/data clinical-trials-pipeline \
    python src/extract_data.py --start-date 2025-01-01 --max-pages 5
```

### Option 2: Local Python

```bash
# Install dependencies
pip install -r requirements.txt

# Run pipeline
python src/extract_data.py --start-date 2024-01-01 --max-pages 10
```

### Command-Line Options

```bash
python src/extract_data.py --help

Options:
  --start-date START_DATE   Start date YYYY-MM-DD (default: 2024-01-01)
  --end-date END_DATE       End date YYYY-MM-DD (default: None)
  --max-pages MAX_PAGES     Max pages to fetch (default: 10)
```



## Exploring the Data

After running the pipeline, query the DuckDB database, you can either use an IDE such as DBeaver or:

```bash
# Install DuckDB CLI (if not already installed)
pip install duckdb

# Open the database
duckdb data/clinical_trials.duckdb
```

## Data Quality Checks

The pipeline runs 4 basic checks after each execution:

1. **No null NCT IDs**: Ensures primary key integrity in silver layer
2. **Valid date format**: Checks all dates follow YYYY-MM-DD pattern
3. **No negative study lengths**: Validates calculated metrics in gold layer
4. **Gold has data**: Ensures aggregations produced results
