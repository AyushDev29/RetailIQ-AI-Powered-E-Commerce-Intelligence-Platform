# Backend Deployment Guide - 24/7 Hosting

## Overview

Deploy the simulator backend to a cloud server so it runs **24/7 automatically** without needing your laptop on.

The scheduler will generate and insert sales data **every day at midnight** automatically.

---

## Why Hosting?

| Local (Laptop) | Hosted (Cloud) |
|---|---|
| ❌ Only runs when ON | ✅ Runs 24/7 |
| ❌ Laptop must stay powered | ✅ Always available |
| ❌ Sleep mode stops it | ✅ Uninterrupted |
| ❌ Limited resources | ✅ Scalable resources |
| ❌ Manual start | ✅ Auto-starts on reboot |
| $0 cost | $1-10/month cost |

---

## Hosting Options (Ranked by Ease)

### Option 1: Render (EASIEST - Recommended for Beginners)

**Cost:** Free tier available, $7/month for small server  
**Setup time:** 5 minutes  
**Difficulty:** ⭐ Very Easy

#### Step 1: Create Account
1. Go to [render.com](https://render.com)
2. Sign up with GitHub or email
3. Click "Create New" → "Web Service"

#### Step 2: Connect Repository
1. Connect your GitHub account
2. Select this project repository
3. If not on GitHub yet:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/YOUR_USERNAME/ecommerce-simulator.git
   git push -u origin main
   ```

#### Step 3: Create Web Service
1. **Name:** `ecommerce-simulator`
2. **Environment:** Python 3.11
3. **Build Command:** `pip install -r requirements.txt`
4. **Start Command:** `python simulator/scheduler.py`
5. **Region:** Choose nearest to you
6. **Plan:** Free (or Starter $7/mo for better performance)

#### Step 4: Configure Environment Variables
In Render dashboard:
1. Go to "Environment" tab
2. Add variables:
   ```
   DB_HOST=your_mysql_host
   DB_PORT=3306
   DB_USER=your_db_user
   DB_PASSWORD=your_db_password
   DB_NAME=ecommerce_db
   ```

#### Step 5: Deploy
1. Click "Create Web Service"
2. Render automatically deploys
3. Check logs in dashboard

**Result:** ✅ Runs automatically every day!

---

### Option 2: Railway.app (EASY - Great Alternative)

**Cost:** $5/month minimum  
**Setup time:** 10 minutes  
**Difficulty:** ⭐⭐ Easy

#### Step 1: Create Account
1. Go to [railway.app](https://railway.app)
2. Sign up with GitHub
3. Create new project

#### Step 2: Add Service
1. Click "New" → "GitHub Repo"
2. Select your repository
3. Railway auto-detects Python

#### Step 3: Configure
In railway.app dashboard:
1. Add environment variables (DB_HOST, DB_USER, etc.)
2. Set start command: `python simulator/scheduler.py`
3. Deploy

**Result:** ✅ Auto-deploys and runs!

---

### Option 3: Heroku (MODERATE - Traditional Choice)

**Cost:** $7-25/month  
**Setup time:** 15 minutes  
**Difficulty:** ⭐⭐⭐ Moderate

#### Step 1: Install Heroku CLI
```bash
# Download from https://devcenter.heroku.com/articles/heroku-cli
heroku login
```

#### Step 2: Create Heroku App
```bash
heroku create ecommerce-simulator
```

#### Step 3: Configure Database (Optional)
```bash
# Use external MySQL (like AWS RDS, PlanetScale)
# Add connection string to config vars
heroku config:set DB_HOST=your_host DB_USER=your_user ...
```

#### Step 4: Deploy
```bash
git push heroku main
```

#### Step 5: Set Scheduler
```bash
heroku ps:type worker
```

**Result:** ✅ Runs in Heroku dyno!

---

### Option 4: AWS EC2 (ADVANCED - Full Control)

**Cost:** $3-15/month  
**Setup time:** 30-45 minutes  
**Difficulty:** ⭐⭐⭐⭐ Advanced

#### Quick Steps:
1. Launch EC2 instance (Ubuntu 22.04)
2. SSH into instance
3. Install Python and MySQL client
4. Clone repository
5. Set up systemd service
6. Enable auto-start

```bash
# On EC2 instance
sudo apt update && sudo apt install python3-pip

# Clone repo
git clone https://github.com/YOUR_USERNAME/ecommerce-simulator.git
cd ecommerce-simulator

# Install dependencies
pip install -r requirements.txt

# Create systemd service
sudo nano /etc/systemd/system/ecommerce-simulator.service
```

```ini
[Unit]
Description=E-Commerce Sales Simulator
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/ecommerce-simulator
Environment="DB_HOST=your_mysql_host"
Environment="DB_USER=your_db_user"
Environment="DB_PASSWORD=your_db_password"
ExecStart=/usr/bin/python3 simulator/scheduler.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start
sudo systemctl daemon-reload
sudo systemctl enable ecommerce-simulator
sudo systemctl start ecommerce-simulator
```

**Result:** ✅ Runs 24/7 on EC2!

---

## Recommended Setup (Render + External MySQL)

### Step 1: Use External MySQL Database

You need a MySQL database that's always accessible (not on your laptop).

#### Option A: PlanetScale (FREE - Recommended)
1. Go to [planetscale.com](https://planetscale.com)
2. Create free account
3. Create new database
4. Get connection string
5. Use in `.env` and Render

#### Option B: AWS RDS
1. Create RDS MySQL instance
2. Get endpoint (e.g., `mydb.xxxxx.us-east-1.rds.amazonaws.com`)
3. Add to environment variables

#### Option C: Azure Database for MySQL
1. Create Azure account
2. Create MySQL server
3. Get hostname and credentials

### Step 2: Deploy to Render

Already covered above. Just make sure to use **external database** connection string.

### Step 3: Monitor

Render dashboard shows:
- ✅ Logs (see if scheduler ran)
- ✅ Uptime
- ✅ Resources used
- ✅ Deployment history

---

## Complete Production Setup

### Architecture:
```
Laptop (closed/off)
        ↓
    Cloud Server (Render/Railway/Heroku)
        ↓
    Scheduler runs daily
        ↓
    Generates 27,585 orders
        ↓
    External MySQL Database (PlanetScale/RDS)
        ↓
    Dashboard/API access data anytime
```

### Database Diagram:
```
Cloud Server              External Database
(Scheduler)              (Always Available)
    |                          |
    ├─ Runs daily at 00:00     |
    ├─ Generates data          |
    └─ Inserts into ────────────→ MySQL
                               (Persistent)
```

---

## Configuration for Hosting

### Create `.env` for Production

```bash
# Database (External)
DB_HOST=your-external-db.com
DB_PORT=3306
DB_USER=your_db_user
DB_PASSWORD=your_secure_password
DB_NAME=ecommerce_db

# Scheduler
SCHEDULER_RUN_TIME=00:00
```

### Create `Procfile` (for Heroku/Railway)

```
worker: python simulator/scheduler.py
```

### Create `runtime.txt` (for Heroku)

```
python-3.11.0
```

---

## Step-by-Step: Deploy to Render (Easiest)

### Complete Setup (10 minutes)

**Step 1: Prepare GitHub Repository**
```bash
cd c:\projects\aiml project2

# Initialize git
git init
git add .
git commit -m "E-Commerce Simulator - Ready for deployment"

# Push to GitHub
git remote add origin https://github.com/YOUR_USERNAME/ecommerce-simulator.git
git branch -M main
git push -u origin main
```

**Step 2: Create Render Account**
- Visit [render.com](https://render.com)
- Sign up with GitHub
- Authorize access to repositories

**Step 3: Create PlanetScale Database**
- Visit [planetscale.com](https://planetscale.com)
- Create free account
- Create new database
- Copy connection string

**Step 4: Deploy to Render**
1. In Render dashboard: "Create" → "Web Service"
2. Select your GitHub repository
3. Configuration:
   ```
   Name: ecommerce-simulator
   Environment: Python 3.11
   Build Command: pip install -r requirements.txt
   Start Command: python simulator/scheduler.py
   Region: (choose nearest)
   Plan: Free or Starter ($7/mo)
   ```
4. Add environment variables:
   ```
   DB_HOST=your_planetscale_host
   DB_USER=your_username
   DB_PASSWORD=your_password
   DB_NAME=ecommerce_db
   ```
5. Click "Create Web Service"

**Step 5: Monitor**
- Render dashboard shows logs
- Check if scheduler ran at 00:00
- Verify data in PlanetScale dashboard

**Result:** ✅ Data generated automatically every day!

---

## Monitoring & Maintenance

### Check if Scheduler is Running

**From Render Dashboard:**
1. Go to your service
2. Click "Logs"
3. Look for messages like:
   ```
   [INFO] Scheduled JOB EXECUTING: 2026-12-10 00:00:00
   [SUCCESS] 27,585 orders and 48,253 items inserted
   ```

### Database Monitoring

**Check data in PlanetScale:**
```sql
SELECT MAX(order_datetime) FROM orders;
SELECT COUNT(*) FROM orders WHERE DATE(order_datetime) = CURDATE();
```

### Automated Backups

Configure automatic backups in PlanetScale:
- Daily backup (keep 7 days)
- Weekly backup (keep 4 weeks)
- Monthly backup (keep 12 months)

---

## Troubleshooting

### "Build Failed"
- Check Procfile syntax
- Verify requirements.txt has all packages
- Check Python version compatibility

### "Database Connection Error"
- Verify DB credentials in Render dashboard
- Check database firewall allows Render IP
- Test connection manually: `mysql -u user -p -h host`

### "Scheduler Not Running"
- Check logs in Render dashboard
- Verify `.env` variables are set
- Restart service in Render dashboard

### "No Data Inserted"
- Check database credentials
- Verify scheduler is actually running
- Look for error messages in logs

---

## Cost Comparison

| Platform | Free | Small | Medium |
|----------|------|-------|--------|
| **Render** | ✅ | $7/mo | $25/mo |
| **Railway** | ❌ | $5/mo | $20/mo |
| **Heroku** | ❌ | $7/mo | $50/mo |
| **AWS EC2** | ❌ | $3/mo | $15/mo |
| **PlanetScale** | ✅ | ✅ | $29/mo |

**Recommended:** Render (Free) + PlanetScale (Free) = **$0/month**

---

## Next Steps After Deployment

### 1. Build API
```bash
python api/main.py
# Access from anywhere: https://your-api.example.com
```

### 2. Build Dashboard
```bash
streamlit run dashboard/app.py
# View live sales data, forecasts, recommendations
```

### 3. Set Up Alerts
- Email when daily simulation completes
- Alert if data not inserted
- Revenue spike notifications

### 4. Advanced Analytics
- ML models for forecasting
- Customer behavior analysis
- Product recommendations

---

## Production Checklist

- [ ] Database is external (PlanetScale/RDS/Azure)
- [ ] Environment variables configured in hosting platform
- [ ] `.env` file never committed to Git
- [ ] GitHub repository is private or secrets protected
- [ ] Scheduler running at specified time
- [ ] Database backups enabled
- [ ] Logs being captured
- [ ] Monitoring set up
- [ ] Error alerts configured
- [ ] API endpoints accessible
- [ ] Dashboard deployed

---

## References

- [Render Docs](https://render.com/docs)
- [Railway Docs](https://docs.railway.app)
- [Heroku Docs](https://devcenter.heroku.com)
- [PlanetScale Docs](https://planetscale.com/docs)
- [AWS RDS](https://aws.amazon.com/rds)

---

## Support

For deployment issues:
1. Check platform-specific documentation
2. Review logs in hosting dashboard
3. Verify database connectivity separately
4. Test scheduler locally first

---

**Result:** Your simulator now runs 24/7 in the cloud! 🚀
