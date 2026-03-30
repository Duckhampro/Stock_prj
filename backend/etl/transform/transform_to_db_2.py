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
    # 1. Đọc dữ liệu từ file JSONL mới nhất
    markets = read_jsonl_to_dataframe(RAW_DIR/"markets")
    
    if not markets.empty:
        # 2. Xử lý và làm sạch dữ liệu
        exchanges = clean_dataframe(markets[["region", "primary_exchanges"]])
        
        # Tách chuỗi và bung (explode) thành nhiều hàng
        exchanges['primary_exchanges'] = exchanges['primary_exchanges'].str.split(', ')
        exchanges = exchanges.explode('primary_exchanges').reset_index(drop=True)

        # 3. Kết nối Database
        DATABASE_TYPE = 'postgresql+psycopg2'
        ENDPOINT = 'postgres-stock'
        USER = 'kham'
        PASSWORD = 'admin'
        PORT = 5432
        DATABASE = 'stockdb'

        # Create database engine
        engine = create_engine(f"{DATABASE_TYPE}://{USER}:{PASSWORD}@{ENDPOINT}:{PORT}/{DATABASE}")

        try:
            # Lấy bảng regions để lấy ID
            regions = pd.read_sql("SELECT region_id, region_name FROM regions", engine)

            # Merge (Join) để lấy ID thay vì tên vùng
            exchanges = pd.merge(
                exchanges, 
                regions,
                left_on="region",
                right_on="region_name"
            )[["region_id", "primary_exchanges"]]

            # Đổi tên cột cho chuẩn database
            exchanges.rename(columns={
                'region_id': 'exchange_region_id', 
                'primary_exchanges': 'exchange_name'
            }, inplace=True)

            # 4. Lưu kết quả
            trans_date = datetime.today().strftime("%Y_%m_%d")
            path_output = PROCESSED_DIR/f"trans_to_db_exchanges/process_exchanges_{trans_date}.jsonl"
            save_to_jsonl(exchanges, path_output)
            
        finally:
            engine.dispose() # Đóng kết nối để tiết kiệm tài nguyên
