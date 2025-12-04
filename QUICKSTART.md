# Quick Start Guide

Get the traffic pipeline running in 10 minutes!

## Prerequisites Check

Before starting, make sure you have:
- [ ] Python 3.8 or higher installed
- [ ] AWS account with S3 and RDS access
- [ ] TomTom API account and key
- [ ] Git installed

## Step-by-Step Setup

### 1. Clone and Setup Python Environment (2 min)

```bash
# Clone the repository
git clone https://github.com/Jaydee007-007/real-time-traffic-pipeline.git
cd real-time-traffic-pipeline

# Create virtual environment
python -m venv .venv

# Activate it
source .venv/bin/activate  # Mac/Linux
# OR
.venv\Scripts\activate  # Windows
```

### 2. Install Dependencies (2 min)

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configure AWS Credentials (1 min)

```bash
# Option A: AWS CLI
aws configure

# Option B: Environment variables
export AWS_ACCESS_KEY_ID='your_key'
export AWS_SECRET_ACCESS_KEY='your_secret'
export AWS_DEFAULT_REGION='us-east-1'
```

### 4. Update Configuration in Code (3 min)

**Edit `batch_ingest.py`:**
```python
# Line 12 - Replace with your TomTom API key
API_KEY = "YOUR_TOMTOM_API_KEY_HERE"

# Line 24 - Replace with your S3 bucket name
DIR = 's3://YOUR-BUCKET-NAME/traffic_raw/'
```

**Edit `transform.py`:**
```python
# Line 18 - Replace with your S3 bucket (raw)
DIR = 's3://YOUR-BUCKET-NAME/traffic_raw/'

# Line 22 - Replace with your S3 bucket (clean)
DIR_WH = 'YOUR-BUCKET-NAME/traffic_clean'
```

**Edit `load_db.py`:**
```python
# Lines 57-60 - Replace with your MySQL credentials
user = "YOUR_MYSQL_USERNAME"
pw = "YOUR_MYSQL_PASSWORD"
endpnt = "YOUR_RDS_ENDPOINT"
db_name = "YOUR_DATABASE_NAME"

# Line 9 - Replace with your S3 bucket
DIR_wh = 'YOUR-BUCKET-NAME/traffic_clean'
```

### 5. Setup Airflow (2 min)

```bash
# Set Airflow home directory
export AIRFLOW_HOME=~/airflow

# Initialize Airflow database
airflow db init

# Create admin user
airflow users create \
    --username admin \
    --password admin \
    --firstname Admin \
    --lastname User \
    --role Admin \
    --email admin@example.com

# Copy pipeline files to Airflow DAGs folder
cp *.py ~/airflow/dags/
```

### 6. Start the Pipeline! (< 1 min)

```bash
# Terminal 1: Start webserver
airflow webserver --port 8080

# Terminal 2: Start scheduler (open a new terminal)
cd real-time-traffic-pipeline
source .venv/bin/activate  # Activate venv again
export AIRFLOW_HOME=~/airflow
airflow scheduler
```

### 7. Monitor Execution

1. Open browser: http://localhost:8080
2. Login with username: `admin`, password: `admin`
3. Find `traffic_pipeline_dag` in the DAGs list
4. Toggle it ON (switch on the left)
5. Click on the DAG name to see execution details

## Verify It's Working

### Check S3:
```bash
aws s3 ls s3://YOUR-BUCKET-NAME/traffic_raw/
aws s3 ls s3://YOUR-BUCKET-NAME/traffic_clean/
```

### Check MySQL:
```bash
mysql -h YOUR_RDS_ENDPOINT -u YOUR_USERNAME -p
```
```sql
USE your_database;
SHOW TABLES;
SELECT COUNT(*) FROM clean_nyc_1;
```

### Check Airflow Logs:
In the Airflow UI, click on a task → View Log

## Troubleshooting

### Issue: "ModuleNotFoundError"
**Solution**: Make sure virtual environment is activated and all packages installed
```bash
source .venv/bin/activate
pip install -r requirements.txt
```

### Issue: "S3 Access Denied"
**Solution**: Check AWS credentials are configured correctly
```bash
aws s3 ls  # Should list your buckets
```

### Issue: "MySQL Connection Failed"
**Solution**: 
- Verify RDS security group allows your IP
- Check credentials are correct
- Ensure RDS is publicly accessible (or use VPN/tunnel)

### Issue: "DAG not showing in Airflow UI"
**Solution**:
```bash
# Make sure files are in the right location
ls ~/airflow/dags/*.py

# Check for Python syntax errors
python ~/airflow/dags/traffic_pipeline_dag.py

# Restart scheduler
# Kill the scheduler process and start again
```

### Issue: "TomTom API 401 Unauthorized"
**Solution**: Verify your API key is valid at https://developer.tomtom.com/

## Next Steps

Once the pipeline is running:
1. Let it collect data for 3 days
2. Query MySQL tables for analysis
3. Create visualizations with your preferred tool
4. Compare congestion patterns between NYC and LA

## Need Help?

- Check Airflow logs in the UI
- Review [SECURITY.md](SECURITY.md) for credential management
- See full [README.md](README.md) for detailed documentation
- Open an issue on GitHub

---

**Estimated total setup time**: 10-15 minutes

**Data collection time**: 3 days (automatic)
