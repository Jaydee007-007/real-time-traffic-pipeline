# Real-Time Traffic Congestion Analysis Pipeline

A micro-batch data engineering pipeline that ingests live traffic data from the TomTom API to analyze and compare congestion patterns between New York City and Los Angeles.

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Airflow](https://img.shields.io/badge/Apache-Airflow-017CEE.svg)](https://airflow.apache.org/)
[![AWS](https://img.shields.io/badge/AWS-S3%20%7C%20MySQL-FF9900.svg)](https://aws.amazon.com/)

## 📋 Project Overview

Urban traffic congestion costs billions annually in lost productivity. This project implements a near real-time data pipeline that continuously ingests traffic data from 10 strategic monitoring points across NYC and LA, enabling comparative analysis of congestion patterns.

### Research Questions

1. Can the pipeline reliably ingest traffic data from 10 monitoring points every 5 minutes for 3 days?
2. What is the average speed and travel time for each city during the collection period?
3. Which city experiences worse congestion overall?
4. What are the peak congestion hours in each city?

## 🏗️ Architecture

### Pipeline Design

The project uses a **micro-batch ingestion approach** orchestrated by Apache Airflow, running scheduled tasks every 5 minutes:

```
TomTom API → Airflow DAG (5-min intervals) → S3 Data Lake → S3 Data Warehouse → MySQL → Analytics
```

**Data Flow:**
1. **Ingestion**: `batch_ingest.py` polls TomTom API and appends raw data to S3 pickle file
2. **Transformation**: `transform.py` cleans data, applies filters, and calculates metrics
3. **Loading**: `load_db.py` loads cleaned data from S3 into MySQL tables (one per location)
4. **Orchestration**: `traffic_pipeline_dag.py` manages the entire workflow

### Why Micro-Batch vs. Streaming?

The original design used Kafka for real-time streaming, but was revised because:
- TomTom API data arrives at discrete 5-minute intervals
- Continuous streaming infrastructure is unnecessary for batch data
- Simplified architecture while maintaining the same data collection frequency

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| **Orchestration** | Apache Airflow |
| **Data Lake** | AWS S3 (raw pickle files) |
| **Data Warehouse** | AWS S3 (cleaned pickle files) |
| **Relational Database** | AWS RDS MySQL |
| **Processing** | Python, Pandas, NumPy |
| **API** | TomTom Traffic Flow API |
| **Storage Format** | Pickle (.pkl) |
| **Connectivity** | s3fs, SQLAlchemy, PyMySQL |

## 📍 Monitoring Locations

The pipeline collects data from 10 strategically selected points across two major cities:

### New York City (5 locations)
| Location ID | Latitude | Longitude | Description |
|------------|----------|-----------|-------------|
| nyc_1 | 40.7505 | -73.9934 | Midtown Manhattan |
| nyc_2 | 40.7306 | -73.9866 | East Village |
| nyc_3 | 40.7128 | -74.0060 | Financial District |
| nyc_4 | 40.7580 | -73.9855 | Central Park South |
| nyc_5 | 40.7061 | -74.0086 | Lower Manhattan |

### Los Angeles (5 locations)
| Location ID | Latitude | Longitude | Description |
|------------|----------|-----------|-------------|
| la_1 | 34.0522 | -118.2437 | Downtown LA |
| la_2 | 34.0407 | -118.2468 | South Central |
| la_3 | 34.0469 | -118.2578 | West LA |
| la_4 | 34.0555 | -118.2498 | Central LA |
| la_5 | 34.0489 | -118.2568 | Mid-Wilshire |

## 📊 Dataset

### Data Source
- **API**: TomTom Traffic Flow Segment Data API
- **Polling Frequency**: Every 5 minutes
- **Collection Duration**: 3 days continuous operation
- **Expected Records**: ~8,640 total records (864 per location over 72 hours)

### Data Attributes

**Collected from TomTom API:**
- `currentSpeed`: Current traffic speed (mph)
- `freeFlowSpeed`: Expected speed under optimal conditions
- `confidence`: Data quality score (0.0-1.0)
- `coordinates`: GPS location (latitude, longitude)

**Enriched by Pipeline:**
- `location`: Unique monitoring point identifier (e.g., nyc_1, la_2)
- `latitude`: GPS latitude coordinate
- `longitude`: GPS longitude coordinate
- `timestamp_utc`: Collection timestamp in UTC (ISO format)
- `congestion_index`: Calculated as `(freeFlowSpeed - currentSpeed) / freeFlowSpeed`
- `error`: Error message for failed API calls (if applicable)

## 🔄 Pipeline Components

### 1. Data Ingestion (`batch_ingest.py`)
**Purpose**: Poll TomTom API every 5 minutes and store raw data

**Process**:
- Defines 10 monitoring locations (5 NYC, 5 LA) with GPS coordinates
- Queries TomTom Flow API for each location
- Appends new batch to existing S3 pickle file (`traffic_raw.pkl`)
- Handles API failures gracefully with error logging
- Uses s3fs for direct S3 read/write operations

**Key Features**:
- Incremental data collection (appends rather than overwrites)
- Error resilience with try-except blocks
- UTC timestamp standardization

### 2. Data Transformation (`transform.py`)
**Purpose**: Clean, validate, and enrich raw traffic data

**Process**:
1. Loads raw pickle file from S3 data lake
2. Converts to Pandas DataFrame for processing
3. Applies data quality filters:
   - Confidence score ≥ 0.7
   - Speed validation (0-150 mph range)
4. Handles missing values via interpolation (grouped by location)
5. Calculates congestion index metric
6. Saves 10 separate cleaned pickle files (one per location) to S3 warehouse

**Key Features**:
- Robust type conversion with error handling
- Group-wise interpolation for missing values
- Removes infinite values from calculations
- Separate files per location for database loading

### 3. Data Loading (`load_db.py`)
**Purpose**: Load cleaned data from S3 into MySQL relational database

**Process**:
1. Loads 10 cleaned pickle files from S3 warehouse
2. Creates MySQL database if it doesn't exist
3. Loads each location's data into separate MySQL table
4. Uses `if_exists='replace'` to avoid duplicates
5. Implements chunked loading (1000 rows) for memory efficiency

**Key Features**:
- SQLAlchemy engine for database connectivity
- Automatic database creation
- Progress logging for each table
- Replaces tables to maintain data consistency

### 4. Orchestration (`traffic_pipeline_dag.py`)
**Purpose**: Airflow DAG to coordinate the entire pipeline

**Configuration**:
- **Schedule**: Every 5 minutes
- **Start Date**: December 1, 2025
- **Catchup**: Disabled (doesn't backfill missed runs)
- **Retries**: 1 retry with 1-minute delay

**Task Dependencies**:
```
ingest_traffic_data → transform_traffic_data → load_traffic_db
```

Each task is a PythonOperator calling the respective module function.

## 📈 Analytics & Insights

### Statistical Methods
- **Descriptive Statistics**: Mean, median, standard deviation for speeds by city
- **Time Series Analysis**: Identification of peak congestion hours
- **Hypothesis Testing**: T-tests comparing average speeds between NYC and LA
- **Correlation Analysis**: Relationship between time-of-day and congestion levels

### Visualizations
1. **Bar Chart**: Average speed comparison between cities (with standard deviation)
2. **Line Chart**: Hourly speed patterns showing peak congestion times
3. **Box Plot**: Speed distribution comparison revealing traffic consistency
4. **Summary Table**: Complete statistics (mean, median, std dev, variance, min, max, range, IQR)

## 🚀 Getting Started

### Prerequisites
```
Python 3.8+
Apache Airflow 2.0+
AWS Account (S3, RDS MySQL)
TomTom API Key
```

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/Jaydee007-007/real-time-traffic-pipeline.git
cd real-time-traffic-pipeline
```

2. **Create virtual environment**
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install apache-airflow pandas numpy requests s3fs sqlalchemy pymysql
```

4. **Configure AWS credentials**
```bash
# For s3fs to work, configure AWS credentials
aws configure
# OR set environment variables:
export AWS_ACCESS_KEY_ID='your_access_key'
export AWS_SECRET_ACCESS_KEY='your_secret_key'
export AWS_DEFAULT_REGION='us-east-1'
```

5. **Update connection details in code**
- Edit `batch_ingest.py`: Add your TomTom API key
- Edit `load_db.py`: Add your MySQL credentials (user, password, endpoint, database)
- Edit S3 bucket paths in all files to match your bucket name

6. **Initialize Airflow**
```bash
export AIRFLOW_HOME=~/airflow
airflow db init
airflow users create \
    --username admin \
    --password admin \
    --firstname Admin \
    --lastname User \
    --role Admin \
    --email admin@example.com
```

7. **Copy files to Airflow DAGs folder**
```bash
cp *.py ~/airflow/dags/
```

### Running the Pipeline

1. **Start Airflow**
```bash
# Terminal 1: Start webserver
airflow webserver --port 8080

# Terminal 2: Start scheduler
airflow scheduler
```

2. **Access Airflow UI**
- Open browser: `http://localhost:8080`
- Login with username: `admin`, password: `admin`
- Enable the `traffic_pipeline_dag` DAG
- Monitor execution in the UI

3. **Manual trigger (optional)**
```bash
airflow dags trigger traffic_pipeline_dag
```

## 📁 Project Structure

```
real-time-traffic-pipeline/
├── batch_ingest.py          # API polling and raw data ingestion to S3
├── transform.py             # Data cleaning, validation, and metric calculation
├── load_db.py              # Load cleaned data from S3 to MySQL
├── traffic_pipeline_dag.py # Airflow DAG orchestration
├── .gitignore              # Git ignore rules
└── README.md               # Project documentation
```

## 🔍 Data Quality & Validation

### Quality Checks Implemented
- **Confidence Filtering**: Only records with confidence ≥ 0.7 are retained
- **Speed Validation**: Both currentSpeed and freeFlowSpeed must be between 0-150 mph
- **Missing Data Handling**: Null values handled via group-wise interpolation by location
- **Infinite Value Removal**: Congestion index calculations remove inf/-inf values
- **Error Logging**: Failed API calls logged with error messages in raw data

### Data Storage Strategy

**Raw Data (Data Lake)**:
- Location: `s3://ece5984-s3-davisu/traffic_raw/`
- File: `traffic_raw.pkl`
- Format: Pickle (Python list of dictionaries)
- Update: Append-only (preserves all historical data)

**Clean Data (Data Warehouse)**:
- Location: `s3://ece5984-s3-davisu/traffic_clean/`
- Files: 10 separate pickle files (one per location)
  - `clean_nyc_1.pkl`, `clean_nyc_2.pkl`, ..., `clean_nyc_5.pkl`
  - `clean_la_1.pkl`, `clean_la_2.pkl`, ..., `clean_la_5.pkl`
- Format: Pickle (Pandas DataFrames)

**Relational Database (MySQL)**:
- Database: `davisu`
- Tables: 10 tables (matching clean file names)
- Update: Replace mode (prevents duplicates)
- Chunking: 1000 rows per batch for memory efficiency

## ✅ Success Criteria

| Category | Metric | Target |
|----------|--------|--------|
| **Reliability** | Successful API calls | >95% |
| **Storage** | Data completeness | 3 days continuous |
| **Performance** | Query response time | <5 seconds |
| **Analytics** | Statistical tests | Complete comparison |
| **Visualization** | Deliverables | 3-4 charts + summary table |

## 🎯 Key Features

1. **Append-Only Data Lake**: Raw data preservation with incremental appends to S3
2. **Separate Location Processing**: Individual clean files and database tables per monitoring point
3. **Robust Error Handling**: Failed API calls logged without stopping pipeline execution
4. **Group-Wise Interpolation**: Missing values filled using location-specific patterns
5. **Idempotent Loading**: MySQL tables replaced on each run to prevent duplicates
6. **Direct S3 Integration**: Uses s3fs for seamless S3 read/write operations
7. **Pickle Serialization**: Efficient binary storage for Python objects
8. **Automatic Database Creation**: Pipeline creates MySQL database if it doesn't exist

## 📝 Future Enhancements

- [ ] Add real-time alerting for severe congestion
- [ ] Expand to additional cities (Chicago, San Francisco)
- [ ] Implement machine learning for congestion prediction
- [ ] Create interactive dashboard with real-time updates
- [ ] Add weather data integration for correlation analysis

## 🤝 Contributing

This is an academic project for ECE 5984 - Data Engineering at Virginia Tech. Feedback and suggestions are welcome!

## 📄 License

This project is part of academic coursework at Virginia Tech.

## 👤 Author

**Davis Ukoli**
- Virginia Tech - M.S. Information Technology
- Course: ECE 5984 - Data Engineering
- GitHub: [@Jaydee007-007](https://github.com/Jaydee007-007)

## 🙏 Acknowledgments

- TomTom for providing the Traffic Flow API
- NYC DOT and Caltrans PeMS for validation data
- Virginia Tech ECE Department

---

**Note**: This pipeline demonstrates data engineering principles including orchestration, data quality management, and cloud storage integration. For production deployment, additional security hardening and scalability testing would be recommended.
