"""
load_db.py
Using pickle.load to match transform.py's pickle.dumps
UPDATED: Using 'replace' to avoid duplicates in MySQL
"""

from sqlalchemy import create_engine
import pickle
from s3fs.core import S3FileSystem


def load_data():
    s3 = S3FileSystem()

    # S3 bucket directory - NO s3:// prefix
    DIR_wh = 'ece5984-s3-davisu/traffic_clean'

    print(f"Loading files from: {DIR_wh}")

    # Get data from S3 bucket as pickle files using pickle.load
    with s3.open(f"{DIR_wh}/clean_nyc_1.pkl", 'rb') as f:
        nyc_1_df = pickle.load(f)
    print("✅ Loaded clean_nyc_1.pkl")

    with s3.open(f"{DIR_wh}/clean_nyc_2.pkl", 'rb') as f:
        nyc_2_df = pickle.load(f)
    print("✅ Loaded clean_nyc_2.pkl")

    with s3.open(f"{DIR_wh}/clean_nyc_3.pkl", 'rb') as f:
        nyc_3_df = pickle.load(f)
    print("✅ Loaded clean_nyc_3.pkl")

    with s3.open(f"{DIR_wh}/clean_nyc_4.pkl", 'rb') as f:
        nyc_4_df = pickle.load(f)
    print("✅ Loaded clean_nyc_4.pkl")

    with s3.open(f"{DIR_wh}/clean_nyc_5.pkl", 'rb') as f:
        nyc_5_df = pickle.load(f)
    print("✅ Loaded clean_nyc_5.pkl")

    with s3.open(f"{DIR_wh}/clean_la_1.pkl", 'rb') as f:
        la_1_df = pickle.load(f)
    print("✅ Loaded clean_la_1.pkl")

    with s3.open(f"{DIR_wh}/clean_la_2.pkl", 'rb') as f:
        la_2_df = pickle.load(f)
    print("✅ Loaded clean_la_2.pkl")

    with s3.open(f"{DIR_wh}/clean_la_3.pkl", 'rb') as f:
        la_3_df = pickle.load(f)
    print("✅ Loaded clean_la_3.pkl")

    with s3.open(f"{DIR_wh}/clean_la_4.pkl", 'rb') as f:
        la_4_df = pickle.load(f)
    print("✅ Loaded clean_la_4.pkl")

    with s3.open(f"{DIR_wh}/clean_la_5.pkl", 'rb') as f:
        la_5_df = pickle.load(f)
    print("✅ Loaded clean_la_5.pkl")

    print("\n✅ All pickle files loaded successfully!")

    # Create sqlalchemy engine to connect to MySQL
    user = "admin"
    pw = "0xUPw3#ooQr><D]o!iD!m4L~BJbJ"
    endpnt = "data-eng-db.cluster-cwgvgleixj0c.us-east-1.rds.amazonaws.com"
    db_name = "davisu"

    # Connect to MySQL server (without specifying a database)
    engine = create_engine(f"mysql+pymysql://{user}:{pw}@{endpnt}")

    # Check if the database already exists
    with engine.connect() as connection:
        db_exists = connection.execute(f"SHOW DATABASES LIKE '{db_name}';").fetchone()
        if not db_exists:
            connection.execute(f"CREATE DATABASE {db_name}")
            print(f"✅ Created database: {db_name}")
        else:
            print(f"✅ Database exists: {db_name}")

    # Reconnect to the specific database
    engine = create_engine(f"mysql+pymysql://{user}:{pw}@{endpnt}/{db_name}")

    print("\nLoading data into MySQL tables...")

    # Insert DataFrames into MySQL DB - using REPLACE to avoid duplicates
    nyc_1_df.to_sql('clean_nyc_1', con=engine, if_exists='replace', index=False, chunksize=1000)
    print("✅ Loaded clean_nyc_1 table")
    nyc_2_df.to_sql('clean_nyc_2', con=engine, if_exists='replace', index=False, chunksize=1000)
    print("✅ Loaded clean_nyc_2 table")
    nyc_3_df.to_sql('clean_nyc_3', con=engine, if_exists='replace', index=False, chunksize=1000)
    print("✅ Loaded clean_nyc_3 table")
    nyc_4_df.to_sql('clean_nyc_4', con=engine, if_exists='replace', index=False, chunksize=1000)
    print("✅ Loaded clean_nyc_4 table")
    nyc_5_df.to_sql('clean_nyc_5', con=engine, if_exists='replace', index=False, chunksize=1000)
    print("✅ Loaded clean_nyc_5 table")

    la_1_df.to_sql('clean_la_1', con=engine, if_exists='replace', index=False, chunksize=1000)
    print("✅ Loaded clean_la_1 table")
    la_2_df.to_sql('clean_la_2', con=engine, if_exists='replace', index=False, chunksize=1000)
    print("✅ Loaded clean_la_2 table")
    la_3_df.to_sql('clean_la_3', con=engine, if_exists='replace', index=False, chunksize=1000)
    print("✅ Loaded clean_la_3 table")
    la_4_df.to_sql('clean_la_4', con=engine, if_exists='replace', index=False, chunksize=1000)
    print("✅ Loaded clean_la_4 table")
    la_5_df.to_sql('clean_la_5', con=engine, if_exists='replace', index=False, chunksize=1000)
    print("✅ Loaded clean_la_5 table")

    print("\n" + "=" * 60)
    print("SUCCESS! All 10 tables loaded to MySQL")
    print("=" * 60)