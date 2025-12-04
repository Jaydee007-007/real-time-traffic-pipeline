"""
transform.py
FIXED - Uses same path format as load_db (no s3:// prefix for clean folder)
"""

import pickle
import pandas as pd
import numpy as np
from s3fs.core import S3FileSystem


def transform_data():
    print("=" * 60)
    print("STARTING TRANSFORM_DATA FUNCTION")
    print("=" * 60)

    s3 = S3FileSystem()

    # S3 bucket directory (raw data) - with s3:// for reading
    DIR = 's3://ece5984-s3-davisu/traffic_raw/'
    print(f"\n1. Looking for raw data in: {DIR}")

    # S3 bucket directory (clean) - NO s3:// prefix to match load_db!
    DIR_WH = 'ece5984-s3-davisu/traffic_clean'
    print(f"   Will save cleaned data to: {DIR_WH}")

    # Load raw pickle
    try:
        print(f"\n2. Loading traffic_raw.pkl...")
        with s3.open('{}/{}'.format(DIR, 'traffic_raw.pkl'), 'rb') as f:
            raw = pickle.loads(f.read())
        print(f"   ✅ Loaded {len(raw)} raw records")
    except Exception as e:
        print(f"   ❌ ERROR loading raw data: {str(e)}")
        return

    if len(raw) == 0:
        print("   ❌ Raw data is EMPTY!")
        return

    print(f"\n3. Converting to DataFrame...")
    df = pd.DataFrame(raw)
    print(f"   ✅ Created DataFrame with {len(df)} rows")

    # Convert timestamps
    df['timestamp_utc'] = pd.to_datetime(df['timestamp_utc'], utc=True)

    # Convert numeric fields
    df['confidence'] = pd.to_numeric(df['confidence'], errors='coerce')
    df['currentSpeed'] = pd.to_numeric(df['currentSpeed'], errors='coerce')
    df['freeFlowSpeed'] = pd.to_numeric(df['freeFlowSpeed'], errors='coerce')

    # Confidence filter
    print(f"\n4. Applying filters...")
    df = df[df['confidence'] >= 0.7]
    print(f"   After confidence filter: {len(df)} rows")

    # Speed validation
    df = df[(df['currentSpeed'].between(0, 150)) &
            (df['freeFlowSpeed'].between(0, 150))]
    print(f"   After speed validation: {len(df)} rows")

    if len(df) == 0:
        print("   ❌ All data filtered out!")
        return

    # Sort
    df = df.sort_values(['location', 'timestamp_utc'])

    # Interpolation
    df['currentSpeed'] = df.groupby('location')['currentSpeed'].transform(lambda x: x.interpolate())
    df['freeFlowSpeed'] = df.groupby('location')['freeFlowSpeed'].transform(lambda x: x.interpolate())

    # Congestion index
    df['congestion_index'] = (df['freeFlowSpeed'] - df['currentSpeed']) / df['freeFlowSpeed']
    df.replace([np.inf, -np.inf], np.nan, inplace=True)
    df = df.dropna()

    print(f"   Final row count: {len(df)}")

    if len(df) == 0:
        print("   ❌ No data to save!")
        return

    # SAVE FILES - using same format as load_db
    print(f"\n5. Saving files...")
    locations = df['location'].unique().tolist()
    print(f"   Found {len(locations)} locations")

    saved_count = 0
    for loc in locations:
        df_loc = df[df['location'] == loc]
        filename = f'clean_{loc}.pkl'
        # Use exact same path format as load_db
        filepath = f'{DIR_WH}/{filename}'

        try:
            with s3.open(filepath, 'wb') as f:
                pickle.dump(df_loc, f)
            print(f"   ✅ Saved {len(df_loc)} rows to {filepath}")
            saved_count += 1
        except Exception as e:
            print(f"   ❌ ERROR saving {filename}: {str(e)}")
            import traceback
            traceback.print_exc()

    print("\n" + "=" * 60)
    print(f"TRANSFORM COMPLETE: Saved {saved_count} files")
    print("=" * 60)