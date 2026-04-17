import requests
import json
import os
from datetime import datetime
from config.constants import RAW_DATA_DIR, API_BASE_URL


def fetch_studies(page_size=100, max_pages=10, start_date=None, end_date=None):
    all_studies = []
    page_token = None

    params = {
        "pageSize": page_size,
    }

    if start_date or end_date:
        query_parts = []

        if start_date:
            query_parts.append(f"AREA[StartDate]RANGE[{start_date},MAX]")

        if end_date:
            query_parts.append(f"AREA[StartDate]RANGE[MIN,{end_date}]")

        params["query.term"] = " AND ".join(query_parts)

    for page in range(max_pages):
        request_params = params.copy()

        if page_token:
            request_params["pageToken"] = page_token

        response = requests.get(API_BASE_URL, params=request_params)

        if response.status_code != 200:
            raise Exception(f"API request failed: {response.status_code}")

        data = response.json()
        studies = data.get("studies", [])

        all_studies.extend(studies)

        print(f"Fetched page {page + 1}, records: {len(studies)}")

        page_token = data.get("nextPageToken")

        # Stop if no more pages
        if not page_token:
            break

    return all_studies


def save_raw_data(data, output_dir=RAW_DATA_DIR):
    os.makedirs(output_dir, exist_ok=True)

    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    file_path = os.path.join(output_dir, f"clinical_trials_{timestamp}.json")

    with open(file_path, "w") as f:
        json.dump(data, f)

    print(f"Saved raw data to {file_path}")

    return file_path