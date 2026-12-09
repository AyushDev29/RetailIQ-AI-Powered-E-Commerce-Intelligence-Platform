# Setup Guide - E-Commerce Intelligence Platform

## Prerequisites

1. **Python 3.8+** - Download from python.org
2. **MySQL 5.7+** - Download from mysql.com or use MariaDB
3. **Git** (optional) - For version control

## Step 1: Install Dependencies

```bash
# Navigate to project directory
cd "c:\projects\aiml project2"

# Install Python packages
pip install -r requirements.txt
```

## Step 2: Setup MySQL Database

### Option A: Using Command Line (Windows)

1. **Start MySQL Server:**
   ```bash
   # If using MySQL as service
   net start MySQL80
   
   # Or use MySQL command line
   mysql -u root -p
   ```

2. **Create Database and Schema:**
   ```bash
   # Login to MySQL
   mysql -u root -p
   
   # Paste contents of database/schema.sql
   source database/schema.sql
   ```

### Option B: Using MySQL Workbench

1. Open MySQL Workbench
2. Create new connection (host: localhost, user: root)
3. Open `database/schema.sql` file
4. Execute the script

### Option C: Using Command Line (Direct)

```bash
mysql -u root -p < database/schema.sql
```

## Step 3: Configure Database Connection

1. **Copy environment template:**
   ```bash
   copy .env.example .env
   ```

2. **Edit `.env` file with your MySQL credentials:**
   ```
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=your_actual_password
   DB_NAME=ecommerce_db
   ```

   **Important:** Replace `your_actual_password` with your MySQL password

3. **Verify configuration in `database/connection.py`**

## Step 4: Test Database Connection

```bash
python database/connection.py
```

Expected output:
```
[OK] Database connection pool created
[OK] Database connection test successful
[OK] Total orders in database: 0
```

If this fails, check:
- MySQL server is running
- Username and password are correct
- Database name exists
- Firewall allows port 3306

## Step 5: Run Simulator with Database

### First Run (Load Master Data)

```bash
python simulator/simulator_with_db.py
```

When prompted:
```
Load master data? (yes/no): yes
```

This loads:
- 73 products into `products` table
- 15 cities into `cities` table
- 10,000 customers into `customers` table

### Generate Daily Sales

```bash
python simulator/simulator_with_db.py
```

Expected output:
```
======================================================================
FLIPKART-STYLE SIMULATOR WITH DATABASE INTEGRATION
======================================================================

[INIT] Initializing Simulator with Database Integration...
[OK] Simulator and Database ready

======================================================================
SIMULATING AND INSERTING: 2026-12-09
======================================================================
[STEP 1/3] Generating orders... (27,585 orders generated)
[STEP 2/3] Inserting orders into database... (27,585 inserted)
[STEP 3/3] Inserting items into database... (48,253 inserted)

[SUCCESS] Daily simulation and insertion complete!
```

## Step 6: Verify Data in Database

```bash
# Open MySQL command line
mysql -u root -p ecommerce_db

# Check data
SELECT COUNT(*) FROM orders;
SELECT COUNT(*) FROM order_items;
SELECT * FROM v_daily_order_summary LIMIT 1;
```

## Step 7: (Optional) Setup Automated Daily Runs

### Windows Task Scheduler

1. Open Task Scheduler
2. Create Basic Task
3. Set to run daily at 00:00 (midnight)
4. Action: Start a program
5. Program: `C:\path\to\python.exe`
6. Arguments: `c:\projects\aiml project2\simulator\simulator_with_db.py`

### Using Windows Batch Script

Create `run_simulator.bat`:
```batch
@echo off
cd C:\projects\aiml project2
python simulator\simulator_with_db.py >> output\simulator.log 2>&1
```

Then schedule this batch file with Task Scheduler.

### Using Python APScheduler

Create `auto_simulator.py`:
```python
import schedule
import time
from simulator.simulator_with_db import SimulatorWithDatabase

def daily_job():
    sim = SimulatorWithDatabase()
    sim.simulate_and_insert_day()

schedule.every().day.at("00:00").do(daily_job)

while True:
    schedule.run_pending()
    time.sleep(60)
```

Then run: `python auto_simulator.py`

## Step 8: Monitor Data

### Check Database Size

```sql
SELECT 
    COUNT(*) as total_orders,
    SUM(total_amount) as total_revenue,
    AVG(total_amount) as avg_order
FROM orders;
```

### View Daily Summary

```sql
SELECT * FROM v_daily_order_summary LIMIT 10;
```

### Check Data Quality

```sql
-- Orders by status
SELECT order_status, COUNT(*) FROM orders GROUP BY order_status;

-- Top categories
SELECT category, COUNT(*) FROM order_items GROUP BY category ORDER BY COUNT(*) DESC;

-- Top cities
SELECT delivery_city, COUNT(*) FROM orders GROUP BY delivery_city ORDER BY COUNT(*) DESC;
```

## Troubleshooting

### "Cannot connect to database"

```
Check:
1. MySQL server is running
2. Database name matches (ecommerce_db)
3. Username and password are correct
4. Port is accessible (default 3306)

Run test:
python database/connection.py
```

### "Module not found: mysql.connector"

```bash
# Install MySQL connector
pip install mysql-connector-python
```

### "Access denied for user 'root'@'localhost'"

```
1. Check password in .env matches MySQL password
2. Reset MySQL password if needed
3. Try connecting manually: mysql -u root -p
```

### "Table doesn't exist"

```
1. Verify schema.sql was executed
2. Check database: USE ecommerce_db; SHOW TABLES;
3. If empty, run: source database/schema.sql;
```

### "Foreign key constraint fails"

```
Make sure to:
1. Load master data first (products, cities, customers)
2. Run: python simulator/simulator_with_db.py
3. When prompted, select "yes" to load master data
```

## Next Steps

After successful setup:

1. **API Server** - `python api/main.py`
   - Provides REST endpoints for data access

2. **Dashboard** - `streamlit run dashboard/app.py`
   - Interactive visualizations

3. **ML Models** - Train forecasting and recommendation models
   - See `ml/forecasting.py` and `ml/recommendations.py`

## File Structure

```
database/
├── schema.sql           # Database schema definition
└── connection.py        # Connection and ORM layer

simulator/
├── live_sales_simulator.py      # Core simulator
└── simulator_with_db.py         # Simulator + database integration

config/
└── data_config.py       # Configuration values

data/
├── products_catalog.csv # Product reference data
├── cities.csv          # City reference data
└── customers_base.csv  # Customer reference data

output/
└── daily_sales/        # Generated CSV files

.env                     # Database credentials (create from .env.example)
```

## Support

For issues or questions:
1. Check troubleshooting section above
2. Review logs in `output/simulator.log`
3. Check database logs: `SHOW ENGINE INNODB STATUS;`

---

**Setup Complete!** Your e-commerce simulation platform is ready to use.
