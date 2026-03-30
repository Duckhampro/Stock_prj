import json
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from datetime import datetime
import os
from pathlib import Path

# Function to get latest file
def get_latest_file(dir):
    list_files = sorted(
    dir.glob("*.jsonl"),
    reverse=True
    )
    if not list_files:
        return None
    
    return list_files[0]

# Load JSON data from a file
def load_jsonl_from_file(filepath):
    return pd.read_json(filepath, lines=True)


def save_json_to_parquet(data, output_filepath):
    # Convert JSON data to a pyarrow Table
    table = pa.Table.from_pandas(pd.DataFrame(data))
    
    # Save the pyarrow Table as a Parquet file
    pq.write_table(table, output_filepath)


def load_db_to_dl(input_directory, output_directory):
    # Get the latest JSON file in the directory
    latest_file = get_latest_file(input_directory)

    if latest_file:
        # Read the JSON file
        data = load_jsonl_from_file(latest_file)
        print(f"Read file: {latest_file}")
        
        # Set the Parquet file name corresponding to the JSON file name
        # Path to the output Parquet file
        filename = os.path.basename(latest_file).replace('.jsonl', ".parquet")
        output_filepath = os.path.join(output_directory, filename)
        
        # Save the JSON data as a Parquet file
        save_json_to_parquet(data, output_filepath)
        print(f"Saved Parquet file: {output_filepath}")
    else:
        print("No JSONL files found in the directory")


# Convert News JSON files to Parquet
# Path to the directory containing the JSON files
input_directory = Path("/opt/airflow/elt/data/raw/news")
# Path to the directory to save the Parquet files
output_directory = Path("/opt/airflow/elt/data/completed/load_api_news_to_dl")
load_db_to_dl(input_directory, output_directory)

# Convert OHLCs JSON files to Parquet
# Path to the directory containing the JSON files
input_directory = Path("/opt/airflow/elt/data/raw/ohlcs")
# Path to the directory to save the Parquet files
output_directory = Path("/opt/airflow/elt/data/completed/load_api_ohlcs_to_dl")
load_db_to_dl(input_directory, output_directory)
