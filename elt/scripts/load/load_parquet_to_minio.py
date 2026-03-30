# Import requirements
import time
import json
import boto3
from pathlib import Path


# ======================
# Config
# ======================
MINIO_ENDPOINT = "http://minio:9000"  # S3 API port
ACCESS_KEY = "admin"
SECRET_KEY = "password123"


# ======================
# MinIO connection
# ======================
s3 = boto3.client(
    "s3",
    endpoint_url=MINIO_ENDPOINT,
    aws_access_key_id=ACCESS_KEY,
    aws_secret_access_key=SECRET_KEY,
)

# Function to get the latest file
def get_latest_file(dir):
    list_files = sorted(
    dir.glob("*.parquet"),
    reverse=True
    )
    if not list_files:
        return None
    
    return list_files[0]

# Function to load parquet file to MinIO
def upload_parquet_to_minio(input_dir, BUCKET_NAME):
    dir = Path(input_dir)
    latest_file = get_latest_file(dir)

    if not latest_file:
        print(f"No parquet file found in {input_dir}")
        return
    
    object_key = latest_file.name

    try: 
        s3.upload_file(
            Filename=str(latest_file),
            Bucket=BUCKET_NAME,
            Key=object_key
        )
        print(f"Uploaded: s3a://{BUCKET_NAME}/{object_key}")
    except Exception as e:
        print(f"Error uploading {latest_file}: {e}")

upload_parquet_to_minio(
    "opt/airflow/elt/data/completed/load_db_to_dl",
    "companies"
)

upload_parquet_to_minio(
    "/opt/airflow/elt/data/completed/load_api_ohlcs_to_dl",
    "ohlcs"
)

upload_parquet_to_minio(
    "/opt/airflow/elt/data/completed/load_api_news_to_dl",
    "news"
)






