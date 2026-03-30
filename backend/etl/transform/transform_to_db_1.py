# Import libraries
import json
import os
from pathlib import Path
from datetime import datetime
import pandas as pd
import numpy as np

# Variables
RAW_DIR= Path("/opt/airflow/backend/data/raw")
PROCESSED_DIR = Path("/opt/airflow/backend/data/processed")

# Function to get latest file
def get_latest_file(dir):
    list_files = sorted(
    dir.glob("*.jsonl"),
    reverse=True
    )
    if not list_files:
        return None
    
    return list_files[0]

# Fucntion to read file .jsonl to dataframe
def read_jsonl_to_dataframe(directory):
    file_name = get_latest_file(directory)
    if file_name:
        return pd.read_json(file_name, lines=True)
    else:
        print("No file found")
        return pd.DataFrame()

# Function to clean dataframe
def clean_dataframe(dataframe):
    return dataframe.replace(r'^\s*$', np.nan, regex=True).drop_duplicates().dropna()

# Function to save dataframe to .jsonl
def save_to_jsonl(dataframe, file):
    file.parent.mkdir(parents=True, exist_ok=True)
    dataframe.to_json(file, orient="records", lines=True)
    print(f"Saved dataframe to {file}")


if __name__ == "__main__":

    # Read latest companies and markets data
    markets = read_jsonl_to_dataframe(RAW_DIR/"markets")
    companies = read_jsonl_to_dataframe(RAW_DIR/"companies")

    # Transform and save regions data
    regions = clean_dataframe(
        markets[["region", "local_open", "local_close"]].rename(columns={
            "region": "region_name",
            "local_open": "region_local_open",
            "local_close": "region_local_close"
        }))
    trans_date = datetime.today().strftime("%Y_%m_%d")
    regions_path = PROCESSED_DIR/"trans_to_db_regions"
    save_to_jsonl(regions, regions_path/f"process_regions_{trans_date}.jsonl")

    # Transform and save industries data
    industries = clean_dataframe(
        companies[["industry", "sector"]].rename(columns={  
            "industry" : "industry_name",
            "sector" : "industry_sector"
    }))
    industries_path = PROCESSED_DIR/"trans_to_db_industries"
    save_to_jsonl(industries, industries_path/f"process_industries_{trans_date}.jsonl")

    # Transform and save SIC industries data
    sic_industries = clean_dataframe(
        companies[["sic", "sicIndustry", "sicSector"]].rename(columns={
            "sic" : "sic_id",
            "sicIndustry" : "sic_industry",
            "sicSector" : "sic_sector"
        }))
    sic_industries_path = PROCESSED_DIR/"trans_to_db_sicindustries"
    save_to_jsonl(sic_industries, sic_industries_path/f"process_sicindustries_{trans_date}.jsonl")


