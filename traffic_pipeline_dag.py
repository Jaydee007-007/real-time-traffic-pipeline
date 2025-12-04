"""
traffic_pipeline_dag.py
Main DAG for real-time traffic data pipeline - micro-batch every 5 minutes
"""

from datetime import timedelta, datetime
from airflow import DAG
from airflow.operators.python_operator import PythonOperator

# Import functions from modules
from batch_ingest import ingest_data
from transform import transform_data
from load_db import load_data

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2025, 12, 1),
    'email': ['airflow@example.com'],
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=1)
}

dag = DAG(
    'traffic_pipeline_dag',
    default_args=default_args,
    description='Real-time traffic pipeline',
    schedule_interval=timedelta(minutes=5),   # Micro-batch every 5 minutes
    catchup=False
)

ingest_task = PythonOperator(
    task_id='ingest_traffic_data',
    python_callable=ingest_data,
    dag=dag
)

transform_task = PythonOperator(
    task_id='transform_traffic_data',
    python_callable=transform_data,
    dag=dag
)

load_task = PythonOperator(
    task_id='load_traffic_db',
    python_callable=load_data,
    dag=dag
)

ingest_task >> transform_task >> load_task
