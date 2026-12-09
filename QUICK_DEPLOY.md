# Quick Deploy to Cloud (5 Minutes)

## Fastest Way: Render + PlanetScale

### Part 1: Prepare Code (2 minutes)

```bash
cd c:\projects\aiml project2

# 1. Create .gitignore
echo ".env" > .gitignore
echo "__pycache__/" >> .gitignore
echo "output/" >> .gitignore
echo "*.log" >> .gitignore

# 2. Initialize Git
git init
git add .
git commit -m "E-Commerce Simulator - Ready for cloud deployment"

# 3. Create GitHub repo (manual or CLI)
# Then push:
git remote add origin https://github.com/YOUR_USERNAME/ecommerce-simulator.git
git branch -M main
git push -u origin main
```

### Part 2: Set Up Database (2 minutes)

**Option A: PlanetScale (Recommended)**
1. Go to https://planetscale.com (free account)
2. Create database "ecommerce_db"
3. Copy connection string:
   ```
   Host: xxxxx.connect.psdb.cloud
   User: xxxxx
   Password: xxxxx
   ```

**Option B: Supabase**
1. Go to https://supabase.com (free PostgreSQL)
2. Create database
3. Get connection details

### Part 3: Deploy to Render (1 minute)

1. Go to https://render.com (free account with GitHub)
2. Click "New" → "Web Service"
3. Select your GitHub repository
4. Settings:
   ```
   Name: ecommerce-simulator
   Build: pip install -r requirements.txt
   Start: python simulator/scheduler.py
   ```
5. Add Environment Variables:
   ```
   DB_HOST=your_planetscale_host
   DB_PORT=3306
   DB_USER=your_user
   DB_PASSWORD=your_password
   DB_NAME=ecommerce_db
   ```
6. Deploy!

✅ **Done!** Scheduler now runs 24/7 in cloud!

---

## Verify It's Working

### Check Logs (Render Dashboard)
```
Look for:
[INFO] SCHEDULED JOB EXECUTING: 2026-12-10 00:00:00
[SUCCESS] 27,585 orders and 48,253 items inserted
```

### Check Database
```sql
-- In PlanetScale console
SELECT MAX(order_datetime) FROM orders;
SELECT COUNT(*) as today_orders 
FROM orders 
WHERE DATE(order_datetime) = CURDATE();
```

---

## Total Cost

- **Render:** $0 (free tier)
- **PlanetScale:** $0 (free tier)
- **GitHub:** $0 (public repo)
- **Total:** **FREE!**

Upgrade to paid only if needed:
- Render Starter: $7/month (more reliable)
- PlanetScale Pro: $39/month (more data)

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "Build failed" | Check requirements.txt, Python version |
| "DB connection error" | Verify credentials, check firewall |
| "No data inserted" | Check logs, run locally to test |
| "Scheduler not running" | Restart service in Render |

---

## Next: Access Your Data

### From Anywhere
```bash
# Connect to cloud database
mysql -u user -p -h your_host ecommerce_db

# Or build API
python api/main.py
```

### Build Dashboard
```bash
streamlit run dashboard/app.py
# Share with team at: https://your-domain.streamlit.app
```

---

**Result: Your data generates automatically 24/7 without your laptop!** 🚀
