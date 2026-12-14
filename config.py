"""Читання налаштувань підключення з файлу .env та змінних середовища."""
import os
from pathlib import Path

ENV_FILE = Path(__file__).with_name(".env")


def load_config() -> dict:
    values = {}
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                values[key.strip()] = value.strip()
    values.update({k: v for k, v in os.environ.items() if k.startswith("DB_")})
    params = {
        "host": values.get("DB_HOST", "localhost"),
        "port": values.get("DB_PORT", "5432"),
        "dbname": values.get("DB_NAME", "postgres"),
        "user": values.get("DB_USER", "postgres"),
    }
    if "DB_PASSWORD" in values:
        params["password"] = values["DB_PASSWORD"]
    return params
