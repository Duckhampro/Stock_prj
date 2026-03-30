# Import libraries
import json
import pandas as pd
import requests
from datetime import datetime, timedelta

# Get the OHLCs of yesterday
date_crawl = (datetime.today() - timedelta(days=1)).strftime("%Y-%m-%d")

#API key for authetication
API_KEY = "08EkcMRGD2bJTDczoRRqEAAn2RKXREx9" 

# Set parameters for API requests
adjust = True
include_otc = True  

# Construct API requests with query parameters
url = f"https://api.massive.com/v2/aggs/grouped/locale/us/market/stocks/{date_crawl}?adjusted={adjust}&include_otc={include_otc}&apiKey={API_KEY}"

# Make a GET request to the API
response = requests.get(url)

# Parse the response JSON
data = response.json()
data = data.get("results", [])

# Serialize the JSON object to a formatted string
json_object = json.dumps(data, indent=4)

# Get yesterday's date formatted as YYYY_MM_DD
date = (datetime.today() - timedelta(days=1)).strftime("%Y_%m_%d")

# Define the file path for saving the JSON data
path = f"/opt/airflow/elt/data/raw/ohlcs/crawl_ohlcs_{date}.jsonl"

# Write the JSON data to a ".jsonl" file
with open(path, "w") as f:
    for item in json_object:
        f.write(json.dumps(item) + "\n")

# Print success message with total news items and file path
print(f"The process of crawling {len(data)} news was successful")
print(f"Saving at {path}")
