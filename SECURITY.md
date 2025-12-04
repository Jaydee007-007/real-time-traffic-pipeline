# Security Notice

## ⚠️ Important: Credentials in Code

This repository contains **hardcoded credentials** in the source files that should be removed before making the repository public or sharing it widely.

### Files Containing Sensitive Information:

1. **`batch_ingest.py`**
   - Line 12: TomTom API Key
   - **Action Required**: Replace with environment variable

2. **`load_db.py`**
   - Lines 57-60: MySQL credentials (username, password, endpoint)
   - **Action Required**: Replace with environment variables or AWS Secrets Manager

### Recommended Security Improvements:

#### Option 1: Environment Variables
```python
import os

# In batch_ingest.py
API_KEY = os.getenv('TOMTOM_API_KEY')

# In load_db.py
user = os.getenv('MYSQL_USER')
pw = os.getenv('MYSQL_PASSWORD')
endpnt = os.getenv('MYSQL_ENDPOINT')
db_name = os.getenv('MYSQL_DATABASE')
```

Then set environment variables:
```bash
export TOMTOM_API_KEY='your_api_key'
export MYSQL_USER='your_username'
export MYSQL_PASSWORD='your_password'
export MYSQL_ENDPOINT='your_endpoint'
export MYSQL_DATABASE='your_database'
```

#### Option 2: Configuration File (with .gitignore)
Create a `config.py` file:
```python
# config.py (add to .gitignore!)
TOMTOM_API_KEY = 'your_api_key'
MYSQL_USER = 'your_username'
MYSQL_PASSWORD = 'your_password'
MYSQL_ENDPOINT = 'your_endpoint'
MYSQL_DATABASE = 'your_database'
```

Then import in your scripts:
```python
from config import TOMTOM_API_KEY, MYSQL_USER, MYSQL_PASSWORD
```

#### Option 3: AWS Secrets Manager (Production)
For production deployments, use AWS Secrets Manager to securely store and retrieve credentials.

### If You've Already Committed Credentials:

If you've already pushed commits with credentials to GitHub, you should:

1. **Rotate all credentials immediately**
   - Generate a new TomTom API key
   - Change MySQL password

2. **Remove credentials from git history**
   ```bash
   # Use git-filter-repo or BFG Repo-Cleaner
   # See: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository
   ```

3. **Update your code to use environment variables**

4. **Force push the cleaned history**
   ```bash
   git push --force
   ```

## Best Practices

- ✅ Use environment variables for all sensitive data
- ✅ Add `config.py` and `.env` to `.gitignore`
- ✅ Never commit API keys, passwords, or tokens
- ✅ Rotate credentials if accidentally exposed
- ✅ Use AWS IAM roles when possible instead of access keys
- ✅ Review code before committing to catch sensitive data

## Academic Project Note

This is an academic project for coursework. While the current implementation includes hardcoded credentials for simplicity, this is **not a production-ready practice**. In real-world scenarios, always use secure credential management.
