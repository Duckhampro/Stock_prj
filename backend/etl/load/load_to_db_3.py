import psycopg2
import json
import os
import pandas as pd
from psycopg2.extras import execute_batch
from pathlib import Path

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

def insert_data_from_jsonl(file_path, table_name, columns, conflict_columns):

    # Check file_path
    if file_path is None:
        print("No file found")
        return
    
    # Read the lastest file to dataframe
    data = pd.read_json(file_path, lines=True)

    if data.empty:
        print(f"No data found in {file_path}")
        return
    
    # Tạo chuỗi tên cột: "col1, col2, col3"
    columns_str = ', '.join(columns)
    
    # Tạo chuỗi placeholder: "%s, %s, %s"
    placeholders = ', '.join(['%s'] * len(columns))
    
    # Tạo chuỗi các cột gây xung đột (ví dụ: "exchange_name")
    conflict_columns_str = ', '.join(conflict_columns)

    query = f"""
        INSERT INTO {table_name} ({columns_str})
        VALUES ({placeholders})
        ON CONFLICT ({conflict_columns_str}) DO NOTHING
    """

    conn = psycopg2.connect(
        host = "postgres-stock",
        database = "stockdb",
        user = "kham",
        password = "admin"
    )

    cur = conn.cursor()
    
    rows = [
    tuple(record[col] for col in columns)
    for _, record in data.iterrows()
    ]

    execute_batch(cur, query, rows, page_size=500)

    conn.commit()
    cur.close()
    conn.close()
    print(f"Inserted data into {table_name}")


if __name__=="__main__":
    # Define the directory and file extension
    directory = PROCESSED_DIR/"trans_to_db_companies"

    # Get the latest file in the directory
    latest_file = get_latest_file(directory)
    
    # Define the table name, columns, and conflict columns
    table_name = 'companies'
    columns = [
        "company_exchange_id", "company_industry_id", "company_sic_id", 
        "company_name", "company_ticket", "company_is_delisted", 
        "company_category", "company_currency", "company_location"
    ]
    conflict_columns = ['company_ticket', 'company_is_delisted']
    
    # Insert data from the JSON file into the PostgreSQL table
    insert_data_from_jsonl(latest_file, table_name, columns, conflict_columns)
