# Import libraries
import requests
import os
import json
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# Variables 
ALPHA_VANTAGE_KEY = os.getenv("ALPHA_VANTAGE_MARKETS_KEY")
ALPHA_VANTAGE_URL = f"https://www.alphavantage.co/query?function=MARKET_STATUS&apikey={ALPHA_VANTAGE_KEY}"


# Crawl data
r = requests.get(ALPHA_VANTAGE_URL)
r.raise_for_status()
data = r.json()["markets"]
print(data)

# Set up file with current date name to store data
crawl_date = datetime.today().strftime("%Y_%m_%d")
BASE_DIR = Path(__file__).resolve().parents[2]
output_file = f"/opt/airflow/backend/data/raw/markets/crawl_markets_{crawl_date}.jsonl"

# Crawl data and store to jsonl file
with open(output_file, "w") as f:
    for row in data:
        f.write(json.dumps(row) + "\n")        



