# 🚀 DEPLOY NOW - 5 Minute Setup

## Goal: Run simulator automatically 24/7 without laptop on

## Solution: Deploy to Cloud (FREE)

---

## Step-by-Step (5 minutes)

### Step 1: Prepare Code (1 min)

```bash
cd c:\projects\aiml project2

# Initialize git
git init
git add .
git commit -m "E-Commerce Simulator Ready"

# Create GitHub account and push
# (Or use: git push -u origin main if already set up)
```

### Step 2: Create Cloud Database (1 min)

**PlanetScale (FREE MySQL in cloud)**

1. Visit: https://planetscale.com
2. Sign up (free account)
3. Create new database "ecommerce_db"
4. Connection string page shows:
   ```
   Host: xxxxx.connect.psdb.cloud
   User: xxxxx
   Password: pscale_xxxx
   Port: 3306
   ```
5. Copy these - you'll need them next

### Step 3: Deploy Scheduler to Render (2 min)

**Render (FREE cloud hosting)**

1. Visit: https://render.com
2. Sign in with GitHub
3. Click "New" → "Web Service"
4. Select your repository
5. Configure:
   ```
   Name: ecommerce-simulator
   Build Command: pip install -r requirements.txt
   Start Command: python simulator/scheduler.py
   Environment:
     DB_HOST = your_planetscale_host
     DB_PORT = 3306
     DB_USER = your_planetscale_user
     DB_PASSWORD = your_planetscale_password
     DB_NAME = ecommerce_db
   ```
6. Click "Create Web Service"
7. Wait for deployment (2-3 minutes)

### Step 4: Verify (1 min)

**Check Render Logs:**
- Go to Render dashboard
- Select your service
- Click "Logs"
- Look for messages like:
  ```
  [INFO] Scheduler running...
  [INFO] SCHEDULED JOB EXECUTING: 2026-12-10 00:00:00
  [SUCCESS] 27,585 orders and 48,253 items inserted
  ```

**Check Database:**
- Go to PlanetScale dashboard
- Open SQL console
- Query:
  ```sql
  SELECT COUNT(*) FROM orders;
  ```
  Should show growing numbers!

---

## ✅ Done!

Your simulator now:
- ✅ Runs every day at midnight
- ✅ Generates 27,585 orders daily
- ✅ Inserts into cloud database
- ✅ Works even with laptop OFF
- ✅ No manual intervention needed
- ✅ FREE (or $7/month for Render Starter)

---

## What's Happening

```
Render Cloud Scheduler          PlanetScale Cloud Database
(Runs at 00:00)                (Stores orders)
      │                               ▲
      │ Generates orders              │
      │ 27,585 per day                │
      └───────────────────────────────┘
              Inserts daily
```

---

## Monitoring

### Daily Check (optional)

```bash
# Connect to cloud database
mysql -u your_user -p -h your_planetscale_host ecommerce_db

# Check orders
SELECT COUNT(*) FROM orders;
SELECT MAX(order_datetime) FROM orders;
SELECT * FROM v_daily_order_summary LIMIT 5;
```

### Render Dashboard

- Always green (running) = ✅ Working
- Red = ❌ Error (check logs)

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Build failed | Check `requirements.txt`, push `.gitignore` |
| DB connection error | Verify credentials in Render env vars |
| No logs showing | Restart service in Render dashboard |
| Data not inserting | Check master data loaded (first run) |

---

## Upgrade Later (Optional)

For better reliability upgrade to:
- **Render Starter:** $7/month (99.99% uptime)
- **PlanetScale Pro:** $39/month (more queries)

For now, free tier is perfect for testing!

---

## Next: Use Your Data

### Option 1: Access from Anywhere
```bash
# Query cloud database from your laptop
mysql -u user -p -h host ecommerce_db
```

### Option 2: Build API (Then Deploy)
```python
# After testing locally
python api/main.py
# Then deploy to Render too
```

### Option 3: Build Dashboard (Then Deploy)
```bash
streamlit run dashboard/app.py
# Then deploy to Streamlit Cloud (free)
```

---

## Key Points

🎯 **What You Get:**
- 27,585 orders generated daily
- Automatic at midnight
- 24/7 availability
- Zero manual work
- Ready for analytics/ML

💰 **Cost:**
- FREE (or $7/month for guaranteed uptime)
- vs $100+/month for dedicated server

⚡ **Speed:**
- 5 minutes to deploy
- vs hours for local setup

---

## References

- **Quick Deploy:** This file (DEPLOY_NOW.md)
- **Detailed Setup:** DEPLOYMENT_GUIDE.md
- **Platforms:**
  - Render: render.com
  - PlanetScale: planetscale.com
  - GitHub: github.com

---

## Success!

After 5 minutes:
✅ Code on GitHub  
✅ Scheduler running in cloud  
✅ Data generating daily  
✅ Database growing automatically  
✅ Zero laptop needed  

**Your simulator is LIVE!** 🚀

---

## Support

Questions? Check:
1. Render logs (error messages)
2. DEPLOYMENT_GUIDE.md (detailed setup)
3. This file (quick reference)

**You've got this!** 💪
