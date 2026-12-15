# Quick Start - Deploy Simulator to GitHub Actions

## 5-Minute Setup

### 1. Push to GitHub

```bash
cd c:\projects\aiml project2
git add .
git commit -m "Deploy simulator to GitHub Actions"
git push
```

### 2. Add Secrets to GitHub

Go to: **https://github.com/AyushDev29/RetailIQ-AI-Powered-E-Commerce-Intelligence-Platform/settings/secrets/actions**

Click **New repository secret** and add:

```
DB_HOST = db.mnmslgcxkldjlulvdsqr.supabase.co
DB_PORT = 5432
DB_USER = postgres
DB_PASSWORD = ayush@292006
DB_NAME = postgres
```

### 3. Test Workflow

Go to: **Actions tab → Daily Sales Data Generation → Run workflow**

### 4. Done! ✅

**The simulator now:**
- ✅ Runs every day at 00:00 UTC
- ✅ Generates 25,000-35,000 realistic orders
- ✅ Inserts to Supabase automatically
- ✅ Runs 24/7 without your laptop
- ✅ Cost: **$0** (GitHub free tier)

---

## Monitor Runs

```bash
# See all past runs
gh run list --repo AyushDev29/RetailIQ-AI-Powered-E-Commerce-Intelligence-Platform

# See latest run details
gh run view <run-id> --log
```

---

## What Gets Inserted Daily

- **~27,000 orders** per day
- **~27,000 items** per day
- **~600M-1B INR** revenue
- **Peak hours:** 11AM-3PM, 7-11PM
- **Payment methods:** UPI (35%), Debit (22%), Wallet (18%), Credit (18%), NetBanking (7%)
- **Order status:** Delivered (90%), In Transit (3%), Returned (5%), Cancelled (2%)

---

## Check Data in Supabase

```sql
SELECT COUNT(*) as total_orders FROM orders WHERE order_date = CURRENT_DATE;
SELECT SUM(total_amount) as daily_revenue FROM orders WHERE order_date = CURRENT_DATE;
```

---

That's it! Your backend is now live on GitHub Actions! 🚀
