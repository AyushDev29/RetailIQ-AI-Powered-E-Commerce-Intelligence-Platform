# E-Commerce Intelligence Platform - Project Structure

## Directory Layout

```
aiml project2/
├── config/                 # Configuration files
│   └── data_config.py     # Product categories, cities, payment methods, etc.
│
├── data/                   # Data files
│   ├── products_catalog.csv      # Product database
│   ├── cities.csv               # Indian cities
│   ├── customers_base.csv       # Customer base
│   └── online_retail_II.xlsx    # Reference UCI dataset
│
├── simulator/              # Sales simulation engine
│   ├── daily_simulator.py       # Generates daily sales from today
│   ├── hourly_simulator.py      # Real-time hourly generation
│   └── patterns.py              # Realistic buying patterns
│
├── database/               # Database layer
│   ├── schema.sql               # SQL schema definition
│   ├── connection.py            # Database connection logic
│   └── models.py                # Data models
│
├── api/                    # FastAPI endpoints
│   ├── main.py                  # FastAPI app
│   ├── routes.py                # API routes
│   └── schemas.py               # Request/response schemas
│
├── dashboard/              # Streamlit dashboard
│   ├── app.py                   # Main dashboard
│   ├── pages/                   # Multi-page dashboard
│   └── components/              # Reusable components
│
├── output/                 # Generated data output
│   ├── daily_sales/             # Daily generated CSVs
│   └── reports/                 # Analysis reports
│
└── archive/                # Old/unused files
    └── [historical generators, old code]
```

## Module Descriptions

### config/
- `data_config.py`: All configuration including product categories, cities, customer segments, payment methods, inflation rates, festival events

### data/
- Reference data for the platform
- Product catalog with pricing
- Customer base
- City information

### simulator/
- **daily_simulator.py**: Main simulator that generates realistic daily sales
- **hourly_simulator.py**: For real-time continuous generation
- **patterns.py**: Encapsulates realistic buying patterns

### database/
- SQL schema for all tables
- Connection pooling and ORM
- Data insertion utilities

### api/
- FastAPI server for data access
- Endpoints for historical, live, and predicted data
- Recommendation and forecast APIs

### dashboard/
- Streamlit multi-page dashboard
- Sales analytics, forecasting, recommendations
- Live monitoring of transactions

### output/
- Generated sales data (before DB insertion)
- Reports and analysis

---

## Next Steps

1. Build live daily simulator (simulator/daily_simulator.py)
2. Create SQL schema (database/schema.sql)
3. Connect simulator to database
4. Build API endpoints
5. Create dashboard
