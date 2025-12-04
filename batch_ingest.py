"""
batch_ingest.py
Ingest TomTom API traffic data every 5 minutes and APPEND to raw pickle on S3
"""

import requests
import pickle
from s3fs.core import S3FileSystem
from datetime import datetime, timezone

def ingest_data():

    API_KEY = "wJHTkR76t0aC2GO52CbSh1pnn4vo0IXX"

    LOCATIONS = {
        "nyc_1": (40.7505, -73.9934),
        "nyc_2": (40.7306, -73.9866),
        "nyc_3": (40.7128, -74.0060),
        "nyc_4": (40.7580, -73.9855),
        "nyc_5": (40.7061, -74.0086),
        "la_1": (34.0522, -118.2437),
        "la_2": (34.0407, -118.2468),
        "la_3": (34.0469, -118.2578),
        "la_4": (34.0555, -118.2498),
        "la_5": (34.0489, -118.2568)
    }

    # S3 bucket directory (data lake)
    DIR = 's3://ece5984-s3-davisu/traffic_raw/'

    s3 = S3FileSystem()

    # Try loading existing raw data to APPEND to it
    try:
        with s3.open('{}/{}'.format(DIR, 'traffic_raw.pkl'), 'rb') as f:
            raw_records = pickle.loads(f.read())
    except Exception:
        raw_records = []   # File does not exist yet → start new list

    new_batch = []

    for loc_name, (lat, lon) in LOCATIONS.items():

        url = (
            "https://api.tomtom.com/traffic/services/4/flowSegmentData/absolute/"
            "10/json?point={}%2C{}&key={}"
        ).format(lat, lon, API_KEY)

        try:
            r = requests.get(url, timeout=10)
            data = r.json()

            new_batch.append({
                "location": loc_name,
                "latitude": lat,
                "longitude": lon,
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "currentSpeed": data["flowSegmentData"]["currentSpeed"],
                "freeFlowSpeed": data["flowSegmentData"]["freeFlowSpeed"],
                "confidence": data["flowSegmentData"]["confidence"]
            })

        except Exception as e:
            new_batch.append({
                "location": loc_name,
                "latitude": lat,
                "longitude": lon,
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "currentSpeed": None,
                "freeFlowSpeed": None,
                "confidence": None,
                "error": str(e)
            })

    # APPEND NEW BATCH
    raw_records.extend(new_batch)

    # Save back to S3
    with s3.open('{}/{}'.format(DIR, 'traffic_raw.pkl'), 'wb') as f:
        f.write(pickle.dumps(raw_records))
