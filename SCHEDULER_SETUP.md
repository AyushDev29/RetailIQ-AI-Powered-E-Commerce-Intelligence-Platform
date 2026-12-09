# Automated Scheduler Setup Guide

## Overview

The scheduler automatically runs the sales simulator every day and inserts the generated data into the MySQL database. This creates a continuous stream of realistic transaction data.

## Files

- `simulator/scheduler.py` - Main scheduler script
- `run_scheduler.bat` - Windows batch runner
- `run_scheduler.ps1` - PowerShell runner

## Setup Methods

### Method 1: Manual Daily Runs (Simple)

Run manually each day:

```bash
cd c:\projects\aiml project2
python simulator\simulator_with_db.py
```

**Pros:** Simple, no setup needed  
**Cons:** Must run manually every day

---

### Method 2: Windows Task Scheduler (Recommended)

Automate daily execution using Windows built-in Task Scheduler.

#### Step 1: Create Batch File

Already created: `run_scheduler.bat`

#### Step 2: Open Task Scheduler

1. Press `Windows + R`
2. Type `taskschd.msc`
3. Click OK

#### Step 3: Create New Task

1. Right-click "Task Scheduler Library"
2. Select "Create Basic Task"
3. Name: "ECommerce Daily Sales Simulator"
4. Description: "Generates and inserts daily e-commerce sales data"
5. Click Next

#### Step 4: Set Trigger

1. Select "Daily"
2. Set time: "00:00" (midnight)
3. Click Next

#### Step 5: Set Action

1. Select "Start a program"
2. Program/script: 
   ```
   C:\projects\aiml project2\run_scheduler.bat
   ```
3. Add arguments (optional):
   ```
   >> C:\projects\aiml project2\output\scheduler.log 2>&1
   ```
4. Start in: 
   ```
   C:\projects\aiml project2
   ```
5. Click Next

#### Step 6: Finish

1. Check "Open the Properties dialog for this task when I click Finish"
2. Click Finish

#### Step 7: Advanced Options (Optional)

In Task Properties:
- **General Tab:**
  - Check "Run whether user is logged in or not"
  - Check "Run with highest privileges"
  
- **Settings Tab:**
  - "If the task fails, restart every: 1 hour"
  - "Stop the task if it runs longer than: 2 hours"

#### Step 8: Test Task

1. Right-click your new task
2. Select "Run"
3. Check `output/scheduler.log` for logs
4. Verify data in database:
   ```sql
   SELECT MAX(order_datetime) FROM orders;
   ```

---

### Method 3: Python APScheduler (Advanced)

For more control and flexibility.

#### Step 1: Install APScheduler

```bash
pip install apscheduler
```

#### Step 2: Create Auto-Scheduler Script

Create `auto_run_scheduler.py`:

```python
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from simulator.simulator_with_db import SimulatorWithDatabase
import logging
import atexit

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize simulator
sim = SimulatorWithDatabase()

# Create scheduler
scheduler = BackgroundScheduler()

def daily_job():
    logger.info("Running daily simulation...")
    sim.simulate_and_insert_day()
    logger.info("Daily simulation complete")

# Schedule daily at midnight (0 0 * * *)
scheduler.add_job(
    daily_job,
    trigger=CronTrigger(hour=0, minute=0),
    id='daily_simulation',
    name='Daily Sales Simulation',
    replace_existing=True
)

# Start scheduler
scheduler.start()
logger.info("Scheduler started. Press Ctrl+C to exit.")

# Shutdown on exit
atexit.register(lambda: scheduler.shutdown())

# Keep running
try:
    import time
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    logger.info("Scheduler stopped")
```

#### Step 3: Run It

```bash
python auto_run_scheduler.py
```

---

### Method 4: Windows Service (Expert)

Run scheduler as a Windows service.

#### Create Service Wrapper

Create `service_wrapper.py`:

```python
import win32serviceutil
import win32service
import win32event
import servicemanager
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from simulator.scheduler import DailyScheduler

class SimulatorService(win32serviceutil.ServiceFramework):
    _svc_name_ = 'ECommerceSimulator'
    _svc_display_name_ = 'E-Commerce Sales Simulator'
    
    def __init__(self, args):
        win32serviceutil.ServiceFramework.__init__(self, args)
        self.isAlive = True
        self.scheduler = None
    
    def SvcStop(self):
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
        self.isAlive = False
    
    def SvcDoRun(self):
        servicemanager.LogMsg(
            servicemanager.EVENTLOG_INFORMATION_TYPE,
            servicemanager.PYS_SERVICE_STARTED,
            (self._svc_name_, '')
        )
        
        self.scheduler = DailyScheduler()
        self.scheduler.run_continuous()

if __name__ == '__main__':
    win32serviceutil.HandleCommandLine(SimulatorService)
```

#### Install Service

```bash
# Install
python service_wrapper.py install

# Start
python service_wrapper.py start

# Stop
python service_wrapper.py stop

# Remove
python service_wrapper.py remove
```

---

## Logging

All execution logs are saved to:
```
output/scheduler.log
output/scheduler_runs.log  (batch file runs)
```

View logs:
```bash
type output\scheduler.log
```

Or in PowerShell:
```powershell
Get-Content output\scheduler.log -Tail 50
```

---

## Monitoring

### Check if Data is Being Generated

```bash
# View latest orders
mysql -u root -p ecommerce_db -e "SELECT * FROM orders ORDER BY order_datetime DESC LIMIT 5;"

# View daily summary
mysql -u root -p ecommerce_db -e "SELECT * FROM v_daily_order_summary LIMIT 10;"

# Total orders count
mysql -u root -p ecommerce_db -e "SELECT COUNT(*) as total_orders FROM orders;"
```

### Database Size

```bash
mysql -u root -p ecommerce_db -e "
  SELECT 
    COUNT(*) as total_orders,
    SUM(total_amount) as total_revenue,
    MAX(order_datetime) as latest_order
  FROM orders;
"
```

---

## Troubleshooting

### "Task did not run"

Check:
1. Task Scheduler -> View All Tasks (search for your task)
2. Right-click -> View History (see errors)
3. Check logs: `output/scheduler.log`

### "Permission denied"

Solution:
1. Run Task Scheduler as Administrator
2. Set task to "Run with highest privileges"
3. Add your user to database user group

### "Cannot connect to database"

Check:
1. MySQL server is running: `net start MySQL80`
2. Database credentials in `.env`
3. Run test: `python database/connection.py`

### "No data being inserted"

Check:
1. Master data loaded: `SELECT COUNT(*) FROM products;` (should be 73)
2. Check logs for errors
3. Verify simulator runs manually: `python simulator\simulator_with_db.py`

---

## Performance Tuning

### Increase Batch Size

For faster inserts with many orders, modify `database/connection.py`:

```python
# Use bulk insert instead of row-by-row
# This can be 10-100x faster
```

### Schedule Off-Peak Time

If database is used for other tasks, schedule at a quiet time:

```python
# Schedule for 2 AM instead of midnight
scheduler.every().day.at("02:00").do(daily_job)
```

### Archive Old Data

Periodically archive old orders to separate tables:

```sql
-- Create archive table
CREATE TABLE orders_archive_2026_nov LIKE orders;

-- Move old data
INSERT INTO orders_archive_2026_nov 
  SELECT * FROM orders 
  WHERE order_date < '2026-12-01';

-- Delete from main table
DELETE FROM orders WHERE order_date < '2026-12-01';
```

---

## Backup Strategy

Recommended backup schedule:

```bash
# Daily backup (3 AM)
mysqldump -u root -p ecommerce_db > backups/ecommerce_$(date +%Y%m%d).sql

# Weekly full backup (Sunday 4 AM)
# Monthly archive (1st of month)
```

---

## Scaling Considerations

### For Large Data Volumes

1. **Partitioning:** Partition orders table by date
   ```sql
   ALTER TABLE orders PARTITION BY RANGE (YEAR(order_date)) ...
   ```

2. **Indexing:** Add more indexes for common queries
   ```sql
   CREATE INDEX idx_orders_city_date_status 
     ON orders(delivery_city, order_date, order_status);
   ```

3. **Archiving:** Move orders older than 1 year to archive tables

4. **Replication:** Set up read replicas for analytics

---

## Next Steps

After scheduler is running:

1. **API Server** - Expose data via REST API
   ```bash
   python api/main.py
   ```

2. **Dashboard** - Visualize data with Streamlit
   ```bash
   streamlit run dashboard/app.py
   ```

3. **ML Models** - Train forecasting models
   ```bash
   python ml/forecasting.py
   ```

---

## Status Indicators

| Status | Meaning | Action |
|--------|---------|--------|
| ✓ Running | Scheduler active | Monitor logs |
| ✗ Failed | Error occurred | Check logs and fix |
| ⏸ Idle | Waiting for next run | Monitor until schedule time |
| ⚠ Warning | Partial success | Review error messages |

---

## Support

For issues:
1. Check logs in `output/`
2. Review this guide's troubleshooting section
3. Run manual test: `python simulator/simulator_with_db.py`
4. Check database: `python database/connection.py`

---

**Scheduler Setup Complete!** Your system now automatically generates and inserts sales data daily.
