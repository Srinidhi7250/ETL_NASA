import pandas as pd
import json
import glob
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Directories
RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
STAGED_DIR = Path(__file__).resolve().parents[1] / "data" / "staged"
STAGED_DIR.mkdir(parents=True, exist_ok=True)

def transform_nasa_data():
    """
    Transforms the latest NASA APOD JSON extract into a clean CSV.
    """

    # Find latest NASA JSON file
    files = sorted(glob.glob(str(RAW_DIR / "nasa_apod_*.json")))
    if not files:
        raise FileNotFoundError("No NASA JSON files found in data/raw/")
    latest_file = files[-1]

    # Load JSON
    with open(latest_file, "r") as f:
        data = json.load(f)

    # Ensure it's a list (APOD API returns a list for count >1)
    if isinstance(data, dict):
        data = [data]

    # Convert to DataFrame
    df = pd.DataFrame(data)

    # Add ETL columns
    df["source"] = "NASA_APOD"
    df["extracted_at"] = pd.Timestamp.now()

    # Save CSV
    output_path = STAGED_DIR / "nasa_apod_cleaned.csv"
    df.to_csv(output_path, index=False)

    print(f"Transformed {len(df)} NASA records saved to {output_path}")
    return df


if __name__ == "__main__":
    transform_nasa_data()
