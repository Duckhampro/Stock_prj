import os
import json
import requests
from datetime import datetime, timedelta
import time

function = "NEWS_SENTIMENT"
sort = "LATEST"
limit = 200
apikey = "54AE7HCTTB55YO8P"

def get_data_by_time_range(time_zone):
    """Get data based on the current time zone range."""
    yesterday = (datetime.today() - timedelta(days=1))
    if time_zone == 1:
        time_from = yesterday.strftime("%Y%m%dT"+"0000")
        time_to = yesterday.strftime("%Y%m%dT"+"0929")
    elif time_zone == 2:
        time_from = yesterday.strftime("%Y%m%dT"+"0930")
        time_to = yesterday.strftime("%Y%m%dT"+"1600")
    else:
        time_from = yesterday.strftime("%Y%m%dT"+"1601")
        time_to = yesterday.strftime("%Y%m%dT"+"2359")
    return time_from, time_to

json_object = []
total = 0

for time_zone in [1, 2, 3]:
    # Call the function to get data
    time_from, time_to = get_data_by_time_range(time_zone)
    print(time_from, time_to)

    # Construct the API URL with query parameters
    url = f'https://www.alphavantage.co/query?function={function}&time_from={time_from}&time_to={time_to}&limit={limit}&apikey={apikey}'
    
    # Make a GET request to the API
    response = requests.get(url)
    
    # Sleep time
    time.sleep(2)

    # Parse the response JSON
    data = response.json()["feed"]
    
    # Append the data to the json_object list
    json_object += data
    
    # Increment the total count of news items
    total += len(data)

# Get yesterday's date formatted as YYYY_MM_DD
date = (datetime.today() - timedelta(days=1)).strftime("%Y_%m_%d")

# Define the file path for saving the JSON data
path = f"/opt/airflow/elt/data/raw/news/crawl_news_{date}.jsonl"

# Write the JSON data to a ".jsonl" file
with open(path, "w") as f:
    for item in json_object:
        f.write(json.dumps(item) + "\n")

# Print success message with total news items and file path
print(f"The process of crawling {total} news was successful")
print(f"Saving at {path}")
