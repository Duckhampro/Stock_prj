import requests
from dotenv import load_dotenv
from datetime import datetime
import os
import json
from pathlib import Path
from time import sleep

load_dotenv()

# Variables 
EXCHANGES = ["NYSE", "NASDAQ"]
SEC_API_URL = "https://api.sec-api.io/mapping/exchange/"
SEC_API_KEY = os.getenv("SEC_API_KEY")





# Define function to crawl data
def fetch_api(exchange):
    try:
        response = requests.get(SEC_API_URL + exchange + "?token=" + SEC_API_KEY)
        response.raise_for_status()
        sleep(1)
        return  response.json()
    except Exception as e:
        print(f"Error fetching {exchange}: {e}")   
        


# Set up file with current date to store data
BASE_DIR = Path(__file__).resolve().parents[2]
crawl_time = datetime.today().strftime("%Y_%m_%d")
output_file = f"/opt/airflow/backend/data/raw/companies/crawl_companies_{crawl_time}.jsonl"


# Crawl data and store
with open(output_file, "w") as f:
    for exchange in EXCHANGES:
        json_data = fetch_api(exchange)
        for row in json_data:
            f.write(json.dumps(row) + "\n")
