# Data Dictionary

Complete reference for all data fields used in the Real-Time Traffic Congestion Analysis Pipeline.

## Raw Data Schema (Data Lake)

**Location**: `s3://ece5984-s3-davisu/traffic_raw/traffic_raw.pkl`  
**Format**: Python list of dictionaries (Pickle serialized)  
**Update Pattern**: Append-only (new batches added every 5 minutes)

| Field Name | Data Type | Description | Example | Source |
|------------|-----------|-------------|---------|--------|
| `location` | string | Unique identifier for monitoring point | `"nyc_1"`, `"la_3"` | Pipeline |
| `latitude` | float | GPS latitude coordinate | `40.7505` | Pipeline |
| `longitude` | float | GPS longitude coordinate | `-73.9934` | Pipeline |
| `timestamp_utc` | string (ISO 8601) | Collection timestamp in UTC | `"2025-12-01T14:30:00.123456+00:00"` | Pipeline |
| `currentSpeed` | float/null | Current traffic speed (mph) | `25.3` | TomTom API |
| `freeFlowSpeed` | float/null | Expected speed under optimal conditions (mph) | `45.0` | TomTom API |
| `confidence` | float/null | Data quality score (0.0-1.0) | `0.85` | TomTom API |
| `error` | string | Error message if API call failed | `"Timeout"` | Pipeline (optional) |

## Clean Data Schema (Data Warehouse)

**Location**: `s3://ece5984-s3-davisu/traffic_clean/clean_{location}.pkl`  
**Format**: Pandas DataFrame (Pickle serialized)  
**Update Pattern**: Replaced on each transform run  
**Files**: 10 separate files (one per monitoring location)

| Field Name | Data Type | Description | Example | Transformation Applied |
|------------|-----------|-------------|---------|----------------------|
| `location` | string | Unique identifier for monitoring point | `"nyc_1"` | Passed through |
| `latitude` | float | GPS latitude coordinate | `40.7505` | Passed through |
| `longitude` | float | GPS longitude coordinate | `-73.9934` | Passed through |
| `timestamp_utc` | datetime | Collection timestamp (UTC-aware) | `2025-12-01 14:30:00+00:00` | Converted to pandas datetime |
| `currentSpeed` | float | Current traffic speed (mph) | `25.3` | Validated (0-150 mph), interpolated if null |
| `freeFlowSpeed` | float | Expected speed under optimal conditions (mph) | `45.0` | Validated (0-150 mph), interpolated if null |
| `confidence` | float | Data quality score (0.0-1.0) | `0.85` | Filtered (≥0.7 only) |
| `congestion_index` | float | Calculated congestion metric (0.0-1.0) | `0.438` | Calculated: (freeFlowSpeed - currentSpeed) / freeFlowSpeed |

### Field Calculations

**Congestion Index Formula**:
```
congestion_index = (freeFlowSpeed - currentSpeed) / freeFlowSpeed
```

**Interpretation**:
- `0.0` = No congestion (current speed = free flow speed)
- `0.5` = Moderate congestion (50% slower than optimal)
- `1.0` = Complete standstill (current speed = 0)
- Negative values removed (indicate speeds above free flow, likely data errors)
- Infinite values removed (divide by zero cases)

## Database Schema (MySQL)

**Database**: `davisu`  
**Tables**: 10 tables (one per location)  
**Table Names**: `clean_nyc_1`, `clean_nyc_2`, ..., `clean_nyc_5`, `clean_la_1`, ..., `clean_la_5`  
**Update Pattern**: Replaced on each load run (`if_exists='replace'`)  
**Loading**: Chunked (1000 rows per batch)

| Column Name | MySQL Type | Nullable | Description |
|------------|------------|----------|-------------|
| `location` | VARCHAR(10) | NO | Location identifier |
| `latitude` | DOUBLE | NO | GPS latitude |
| `longitude` | DOUBLE | NO | GPS longitude |
| `timestamp_utc` | DATETIME | NO | UTC timestamp |
| `currentSpeed` | DOUBLE | NO | Current speed (mph) |
| `freeFlowSpeed` | DOUBLE | NO | Free flow speed (mph) |
| `confidence` | DOUBLE | NO | Confidence score |
| `congestion_index` | DOUBLE | NO | Congestion metric |

## Monitoring Locations Reference

### New York City (NYC)

| Location ID | Latitude | Longitude | Approximate Area |
|-------------|----------|-----------|------------------|
| `nyc_1` | 40.7505 | -73.9934 | Midtown Manhattan (Times Square area) |
| `nyc_2` | 40.7306 | -73.9866 | East Village / Lower East Side |
| `nyc_3` | 40.7128 | -74.0060 | Financial District (Wall Street area) |
| `nyc_4` | 40.7580 | -73.9855 | Central Park South / Columbus Circle |
| `nyc_5` | 40.7061 | -74.0086 | Lower Manhattan / Tribeca |

### Los Angeles (LA)

| Location ID | Latitude | Longitude | Approximate Area |
|-------------|----------|-----------|------------------|
| `la_1` | 34.0522 | -118.2437 | Downtown LA (City Hall area) |
| `la_2` | 34.0407 | -118.2468 | South Central LA |
| `la_3` | 34.0469 | -118.2578 | West LA / Pico-Union |
| `la_4` | 34.0555 | -118.2498 | Central LA / Historic Core |
| `la_5` | 34.0489 | -118.2568 | Mid-Wilshire / Koreatown |

## Data Quality Rules

### Ingestion Stage
- All fields collected, including errors
- No filtering applied
- Timestamps added immediately upon collection
- Failed API calls recorded with error messages

### Transformation Stage

**Filters Applied**:
1. **Confidence Filter**: `confidence >= 0.7`
   - Removes low-quality measurements
   - Typical removal: ~5-10% of records

2. **Speed Validation**: `0 <= speed <= 150 mph`
   - Removes physically impossible values
   - Applies to both currentSpeed and freeFlowSpeed
   - Typical removal: <1% of records

3. **Null Handling**: Group-wise interpolation
   - Missing values filled using location-specific patterns
   - Only applied after confidence/speed filters
   - Uses pandas `.interpolate()` method

4. **Infinite Value Removal**: Post-calculation cleanup
   - Removes inf/-inf from congestion_index
   - Removes rows where division by zero occurred

### Loading Stage
- All records in clean files loaded to MySQL
- No additional filtering
- Tables replaced to prevent duplicates

## Data Provenance

### Raw Data Origin
**Source**: TomTom Traffic Flow API  
**Collection Method**: GPS probes, traffic sensors, fleet management systems  
**Aggregation**: TomTom proprietary algorithms  
**Update Frequency**: Real-time (accessed every 5 minutes by our pipeline)  
**API Documentation**: https://developer.tomtom.com/traffic-api/documentation

### Data Lineage

```
TomTom GPS/Sensors
    ↓
TomTom Aggregation (T+0)
    ↓
TomTom API (T+2 min)
    ↓
batch_ingest.py → S3 Raw (T+5 min)
    ↓
transform.py → S3 Clean (T+5 min + processing)
    ↓
load_db.py → MySQL (T+5 min + processing)
```

## Expected Data Volume

### Collection Period
- **Duration**: 3 days (72 hours)
- **Frequency**: Every 5 minutes
- **Intervals per day**: 288 (24 * 60 / 5)
- **Total intervals**: 864 (288 * 3)

### Expected Records
- **Per location**: 864 records
- **Total locations**: 10
- **Total raw records**: 8,640
- **After filtering**: ~7,776-8,208 records (90-95% retention)

### Storage Size Estimates
- **Raw pickle**: ~2-3 MB
- **Clean pickles**: ~1-2 MB (10 files combined)
- **MySQL database**: ~500 KB - 1 MB

## Usage Examples

### Query Average Speed by City
```sql
-- NYC average
SELECT AVG(currentSpeed) as avg_speed 
FROM clean_nyc_1 
UNION ALL SELECT AVG(currentSpeed) FROM clean_nyc_2
UNION ALL SELECT AVG(currentSpeed) FROM clean_nyc_3
UNION ALL SELECT AVG(currentSpeed) FROM clean_nyc_4
UNION ALL SELECT AVG(currentSpeed) FROM clean_nyc_5;

-- LA average  
SELECT AVG(currentSpeed) as avg_speed 
FROM clean_la_1 
UNION ALL SELECT AVG(currentSpeed) FROM clean_la_2
UNION ALL SELECT AVG(currentSpeed) FROM clean_la_3
UNION ALL SELECT AVG(currentSpeed) FROM clean_la_4
UNION ALL SELECT AVG(currentSpeed) FROM clean_la_5;
```

### Find Peak Congestion Hours
```sql
SELECT 
    HOUR(timestamp_utc) as hour,
    AVG(congestion_index) as avg_congestion
FROM clean_nyc_1
GROUP BY HOUR(timestamp_utc)
ORDER BY avg_congestion DESC
LIMIT 5;
```

### Compare Speed Variance
```sql
SELECT 
    location,
    STDDEV(currentSpeed) as speed_variance,
    MIN(currentSpeed) as min_speed,
    MAX(currentSpeed) as max_speed
FROM clean_nyc_1
GROUP BY location;
```

## Notes

- **Timezone**: All timestamps are in UTC. Convert to local time (EST/PST) for analysis
- **Data Gaps**: Failed API calls create gaps in the timeline
- **Congestion Index**: Values >1.0 or <0.0 should not occur after cleaning
- **Confidence Scores**: Higher values indicate more reliable measurements
- **Speed Units**: All speeds in miles per hour (mph)

---

For questions about specific fields or data quality, refer to the main [README.md](README.md) or [SECURITY.md](SECURITY.md) documentation.
