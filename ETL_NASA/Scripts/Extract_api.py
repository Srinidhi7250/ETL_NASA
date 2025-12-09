import json
from pathlib import Path
from datetime import datetime
import requests
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Read NASA API key
NASA_API_KEY = os.getenv("NASA_API_KEY", "DEMO_KEY")

# Output directory (same style as your weather extractor)
DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
DATA_DIR.mkdir(parents=True, exist_ok=True)


def extract_nasa_data(count=1):
    """
    Extracts NASA APOD (Astronomy Picture of the Day) data.
    Saves JSON output into /data/raw just like your weather API.
    """
    url = "https://api.nasa.gov/planetary/apod"
    params = {
        "api_key": NASA_API_KEY,
        "count": count  # fetch multiple random images if needed
    }

    resp = requests.get(url, params=params)
    resp.raise_for_status()
    data = resp.json()

    # Save with timestamp
    filename = DATA_DIR / f"nasa_apod_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    filename.write_text(json.dumps(data, indent=2))

    print(f"Extracted NASA APOD data saved to: {filename}")
    return data


if __name__ == "__main__":
    extract_nasa_data()
