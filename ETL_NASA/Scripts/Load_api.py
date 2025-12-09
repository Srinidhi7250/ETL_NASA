import os
import time
import pandas as pd
import requests
from supabase import create_client
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
load_dotenv()

supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

# Directories
BASE_DIR = Path(__file__).resolve().parents[1]
STAGED_DIR = BASE_DIR / "data" / "staged"
IMAGE_DIR = BASE_DIR / "data" / "images"
CSV_PATH = STAGED_DIR / "nasa_apod_cleaned.csv"

IMAGE_DIR.mkdir(parents=True, exist_ok=True)

def download_image(url):
    """Downloads image and returns saved file path."""
    try:
        if not url:
            return None

        filename = url.split("/")[-1]  # Extract filename
        save_path = IMAGE_DIR / filename

        # If file not already downloaded
        if not save_path.exists():
            response = requests.get(url, stream=True)
            response.raise_for_status()

            with open(save_path, "wb") as file:
                for chunk in response.iter_content(1024):
                    file.write(chunk)

        return str(save_path)
    except Exception as e:
        print(f"Error downloading {url}: {e}")
        return None

def load_nasa_to_supabase():
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"File not found: {CSV_PATH}")

    df = pd.read_csv(CSV_PATH)

    # Convert timestamp
    if "extracted_at" in df.columns:
        df["extracted_at"] = pd.to_datetime(df["extracted_at"]).dt.strftime("%Y-%m-%dT%H:%M:%S")

    batch_size = 20
    for i in range(0, len(df), batch_size):

        batch_df = df.iloc[i:i + batch_size]
        batch = batch_df.where(pd.notnull(batch_df), None).to_dict("records")

        values = []

        for r in batch:
            date = r["date"]
            title = str(r["title"]).replace("'", "''")
            explanation = str(r["explanation"]).replace("'", "''")
            media_type = r["media_type"]
            image_url = r["url"] if media_type == "image" else None
            extracted_at = r["extracted_at"]

            # Download image
            image_path = download_image(image_url)

            values.append(
                f"('{date}', '{title}', '{explanation}', '{media_type}', '{image_path}', '{extracted_at}')"
            )

        insert_sql = (
            "INSERT INTO nasa_apod (date, title, explanation, media_type, image_url, inserted_at) "
            f"VALUES {','.join(values)};"
        )

        supabase.rpc("execute_sql", {"query": insert_sql}).execute()
        print(f"Inserted rows {i+1} — {min(i+batch_size, len(df))}")
        time.sleep(0.5)

    print("NASA APOD load completed.")

if __name__ == "__main__":
    load_nasa_to_supabase()
