# Import libraries
import json
import os
from pathlib import Path
from datetime import datetime
import pandas as pd
import numpy as np
from sqlalchemy import create_engine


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

    # Read the latest companies JSON file
    companies_json = read_jsonl_to_dataframe(RAW_DIR/"companies")
    date = datetime.today().strftime("%Y_%m_%d")

    # Create a DataFrame for companies
    companies = clean_dataframe(companies_json[["exchange", "industry", "sector", "sic", "name", "ticker", "isDelisted", "category", "currency", "location"]]
                                .rename(columns={
            "exchange": "company_exchange", 
            "industry": "company_industry", 
            "sector": "company_sector", 
            "sic": "company_sic_id", 
            "name": "company_name", 
            "ticker": "company_ticket", 
            "isDelisted": "company_is_delisted", 
            "category": "company_category", 
            "currency": "company_currency", 
            "location": "company_location"
        }
    ))

    # Filter companies DataFrame for specific exchanges and currency
    companies = companies[companies["company_exchange"].isin(["NYSE", "NASDAQ"])]
    companies = companies[companies["company_currency"] == "USD"]

    # Database connection parameters
    DATABASE_TYPE = 'postgresql+psycopg2'
    ENDPOINT = 'postgres-stock'
    USER = 'kham'
    PASSWORD = 'admin'
    PORT = 5432
    DATABASE = 'stockdb'

    # Create database engine
    engine = create_engine(f"{DATABASE_TYPE}://{USER}:{PASSWORD}@{ENDPOINT}:{PORT}/{DATABASE}")

    # Read data from exchanges and industries tables into DataFrames
    try:
        exchanges = pd.read_sql("SELECT * FROM exchanges", engine)
        industries = pd.read_sql("SELECT * FROM industries", engine)
    finally:
        engine.dispose()

    # Merge companies DataFrame with exchanges
    companies = pd.merge(
        companies, 
        exchanges, 
        left_on="company_exchange", 
        right_on="exchange_name"
    )[
        [
            "exchange_id", 
            "company_industry", 
            "company_sector", 
            "company_sic_id", 
            "company_name", 
            "company_ticket", 
            "company_is_delisted", 
            "company_category", 
            "company_currency", 
            "company_location"
        ]
    ]

    # Merge companies DataFrame with industries
    companies = pd.merge(
        companies, 
        industries, 
        left_on=["company_industry", "company_sector"], 
        right_on=["industry_name", "industry_sector"],
        how="left"
    )[
        [
            "exchange_id", 
            "industry_id", 
            "company_sic_id", 
            "company_name", 
            "company_ticket", 
            "company_is_delisted", 
            "company_category", 
            "company_currency", 
            "company_location"
        ]
    ]

    # Clean the final companies DataFrame
    companies = clean_dataframe(companies)

    # Rename columns for clarity
    new_columns = {"exchange_id": "company_exchange_id", "industry_id": "company_industry_id"}
    companies.rename(columns=new_columns, inplace=True)

    # Save the final companies DataFrame to a JSON file
    path = PROCESSED_DIR/f"trans_to_db_companies/process_companies_{date}.jsonl"
    save_to_jsonl(companies, path)

