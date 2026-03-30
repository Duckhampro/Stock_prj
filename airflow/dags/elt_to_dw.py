from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator
from airflow.utils.dates import days_ago
from datetime import timedelta
import sys
import subprocess
import logging

# Add the paths to sys.path
sys.path.append('/opt/airflow/elt/scripts/transform')
import transform_to_dw_1
import transform_to_dw_2
import transform_to_dw_3

default_args = {
    'owner': 'airflow',
    'depend_on_past': False,
    'email_on_failure': True,
    'email_on_retry': True,
    'retries': 1,
    'retry_delay': timedelta(minutes=1)
}

with DAG(
    dag_id='ETL_to_Data_Warehouse',
    default_args=default_args,
    description='ETL DAG for Data Warehouse',
    schedule_interval='1 1 * * *', # Chay khi duoc kich hoat boi DAG khac
    start_date=days_ago(1),
    catchup=False,
) as dag:
    crawl_news = BashOperator(
        task_id='crawl_news',
        bash_command='python /opt/airflow/elt/scripts/extract/crawl_news.py'
    )
    crawl_ohlcs = BashOperator(
        task_id='crawl_ohlcs',
        bash_command='python /opt/airflow/elt/scripts/extract/crawl_ohlcs.py',
    )
    load_api_to_parquet = BashOperator(
        task_id='load_api_to_parquet',
        bash_command='python /opt/airflow/elt/scripts/load/load_api_to_parquet.py',
    )

    load_db_to_parquet = BashOperator(
        task_id='load_db_to_parquet',
        bash_command='python /opt/airflow/elt/scripts/load/load_db_to_parquet.py',
    )

    load_parquet_to_minio = BashOperator(
        task_id='load_parquet_to_minio',
        bash_command='python /opt/airflow/elt/scripts/load/load_parquet_to_minio.py',
        do_xcom_push=True,
    )

    def process_latest_files(**kwargs):
        ti = kwargs['ti']
        latest_files = ti.xcom_pull(task_ids='load_parquet_to_minio')
        
        if latest_files is None:
            logging.error("No files were pulled from XCom. Check the 'load_parquet_to_minio' task.")
            raise ValueError("No files were pulled from XCom. Check the 'load_parquet_to_minio' task.")
        
        logging.info(f"Files pulled from XCom: {latest_files}")

        file_list = latest_files.strip().split('\n')
                
        for file_path in file_list:
            if "datalake/companies" in file_path:
                process_companies(file_path)
            elif "datalake/ohlcs" in file_path:
                process_ohlcs(file_path)
            elif "datalake/news" in file_path:
                process_news(file_path)

    def process_companies(parquet_path):
        transform_to_dw_1.process(parquet_path)

    def process_ohlcs(parquet_path):
        transform_to_dw_2.process(parquet_path)

    def process_news(parquet_path):
        transform_to_dw_3.process(parquet_path)

    process_files = PythonOperator(
        task_id='process_latest_files',
        python_callable=process_latest_files,
        provide_context=True,
    )

    # Định nghĩa thứ tự chạy các task
    crawl_news >> load_api_to_parquet
    crawl_ohlcs >> load_api_to_parquet
    crawl_news >> load_db_to_parquet
    crawl_ohlcs >> load_db_to_parquet
    load_api_to_parquet >> load_parquet_to_minio
    load_db_to_parquet >> load_parquet_to_minio
    load_parquet_to_minio >> process_files



