# E-Commerce Intelligence Platform

AI-powered e-commerce simulation and intelligence platform using realistic Indian retail patterns (Flipkart-style).

## 🚀 NOW AVAILABLE: Cloud Deployment

**Run the simulator automatically 24/7 without your laptop!**

- ✅ Deploy to Render (FREE) in 5 minutes
- ✅ Use PlanetScale cloud database (FREE)
- ✅ Generates 27,585 orders daily automatically
- ✅ Zero manual intervention needed

**→ See: [DEPLOY_NOW.md](DEPLOY_NOW.md) for quick 5-minute setup**

## Overview

This platform:
- **Simulates** realistic daily e-commerce transactions (27,585+ orders/day)
- **Stores** all transaction data in MySQL database (cloud or local)
- **Schedules** automatic daily data generation (runs at midnight)
- **Forecasts** future sales using ML models
- **Recommends** products using collaborative filtering
- **Visualizes** everything through an interactive Streamlit dashboard

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Database
Update `.env` with your MySQL credentials:
```
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=ecommerce_db
```

### 3. Create Database Schema
```bash
mysql -u root -p < database/schema.sql
```

### 4. Start Daily Simulator
```bash
python simulator/daily_simulator.py
```

### 5. Launch Dashboard
```bash
streamlit run dashboard/app.py
```

### 6. API Server
```bash
python api/main.py
```

## Project Structure

```
config/          - Configuration files
data/            - Reference data (products, cities, customers)
simulator/       - Sales generation engine
database/        - SQL schema and connections
api/             - FastAPI endpoints
dashboard/       - Streamlit visualizations
output/          - Generated data
archive/         - Old code
```

## Features

### Sales Simulator
- Realistic daily transactions (50K-70K orders/day)
- Peak hours (11 AM-3 PM, 7-11 PM)
- Weekend boosts, festival spikes
- Multiple payment methods
- Realistic discount patterns

### Database
- Historical transactions
- Real-time simulated sales
- Customer data
- Product catalog
- Predictions and recommendations

### Analytics
- Sales trends and patterns
- Category performance
- Geographic distribution
- Customer segments

### ML Models
- Sales forecasting (ARIMA, Prophet, XGBoost)
- Product recommendations (collaborative filtering)
- Customer behavior analysis

### Dashboard
- Real-time sales monitoring
- Sales forecasting visualization
- Recommendation analytics
- Performance metrics

## Technology Stack

- **Backend**: Python, FastAPI, MySQL
- **Data**: Pandas, NumPy, Scikit-learn, XGBoost
- **Frontend**: Streamlit, Plotly
- **Database**: MySQL

## Configuration

All configuration is in `config/data_config.py`:
- Product categories and pricing
- Indian cities and demographics
- Customer segments
- Payment methods (UPI, Credit Card, COD, etc.)
- Inflation rates (2000-2026)
- Festival events and demand multipliers
- GST rates by category

## Data Flow

```
Live Simulator
    ↓
Realistic Daily Sales (50K+ orders)
    ↓
MySQL Database
    ↓
API Endpoints
    ↓
Streamlit Dashboard
```

---

## Status

- [x] Project structure
- [x] Data configuration
- [x] Base data generation (products, cities, customers)
- [ ] Live daily simulator
- [ ] Database schema
- [ ] Database connection
- [ ] API endpoints
- [ ] Dashboard
- [ ] ML models

---

For detailed structure, see `PROJECT_STRUCTURE.md`
