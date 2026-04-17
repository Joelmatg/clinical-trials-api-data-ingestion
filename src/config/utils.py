from pathlib import Path


def load_sql(file_path: str) -> str:
    return Path(file_path).read_text()