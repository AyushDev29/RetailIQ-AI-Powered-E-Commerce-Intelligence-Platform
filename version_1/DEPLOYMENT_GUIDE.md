# Deployment Guide - GitHub Actions Scheduler

## Setup Instructions

### Step 1: Push Code to GitHub

```bash
cd c:\projects\aiml project2
git add .
git commit -m "Add daily simulator with Supabase integration"
git push -u origin main
```

### Step 2: Add GitHub Secrets

Go to: **GitHub Repo → Settings → Secrets and variables → Actions → New repository secret**

Add these secrets (from your `.env` file):

| Secret Name | Value |
|------------|-------|
| `DB_HOST` | `db.mnmslgcxkldjlulvdsqr.supabase.co` |
| `DB_PORT` | `5432` |
| `DB_USER` | `postgres` |
| `DB_PASSWORD` | `ayush@292006` |
| `DB_NAME` | `postgres` |

### Step 3: Verify Workflow

1. Go to **Actions** tab in GitHub
2. Click **Daily Sales Data Generation**
3. Click **Run workflow** to test immediately
4. Check if it succeeds ✅

### Step 4: Schedule Customization

Edit `.github/workflows/daily_simulator.yml` to change run time:

```yaml
on:
  schedule:
    - cron: '0 0 * * *'  # 00:00 UTC daily
    # Examples:
    # '0 2 * * *'   = 2 AM UTC
    # '0 */6 * * *' = Every 6 hours
```

## How It Works

1. **GitHub Actions runs at scheduled time** (00:00 UTC daily)
2. **Clones your repository**
3. **Installs Python dependencies**
4. **Runs: `python insert_to_db.py`**
5. **Simulator generates realistic sales data**
6. **Data inserted to Supabase in safe 50-order batches**
7. **Saves CSV backup to artifacts** (30 days)
8. **Sends failure notification if error occurs**

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Workflow won't trigger | Check cron syntax at crontab.guru |
| Connection failed | Verify GitHub Secrets are correct |
| Timeout | Reduce batch size in `insert_to_db.py` |
| Data not in DB | Check Supabase connection logs |

## Cost

**100% FREE**
- 2,000 free GitHub Actions minutes per month
- Our daily run: ~10 minutes
- Enough for 200 days of daily runs

## Monitoring

```bash
# View last run logs
gh run list --repo AyushDev29/RetailIQ-AI-Powered-E-Commerce-Intelligence-Platform

# View specific run
gh run view <run-id> --log
```

---

**Once set up, your simulator runs automatically every day! ✅**
