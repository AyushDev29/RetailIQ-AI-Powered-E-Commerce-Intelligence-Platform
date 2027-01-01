"""Illustrative branch profiles for the company simulation."""
from .store_simulator import Store

COMPANY_STORES = {
    "MUM101": Store("MUM101", "Mumbai", weekday_visitors=2600, conversion=.75),
    "DEL101": Store("DEL101", "Delhi", weekday_visitors=3100, conversion=.71),
    "BLR101": Store("BLR101", "Bengaluru", weekday_visitors=2100, conversion=.76),
    "PUN101": Store("PUN101", "Pune", weekday_visitors=1900, conversion=.73),
    "HYD101": Store("HYD101", "Hyderabad", weekday_visitors=2400, conversion=.72),
    "MAA101": Store("MAA101", "Chennai", weekday_visitors=2300, conversion=.74),
}
DEFAULT_COMPANY_STORES = ("MUM101", "DEL101", "BLR101")

# Provisional synthetic mix assumptions for the demo. These are not claims about
# measured city purchasing behavior; update them if local evidence becomes available.
BRANCH_DEPARTMENT_FACTORS = {
    "MUM101": {
        "Dairy & Chilled": 1.20, "Fresh Produce": 1.18, "Beverages": 1.10,
        "Home Care": 0.92,
    },
    "DEL101": {
        "Food & Staples": 1.20, "Home Care": 1.15, "Apparel": 1.12,
        "Beverages": 0.92,
    },
    "BLR101": {
        "Beverages": 1.18, "Packaged Food": 1.15, "Personal Care": 1.12,
        "Food & Staples": 0.92,
    },
    "PUN101": {
        "Food & Staples": 1.16, "Home Care": 1.10, "Packaged Food": 1.08,
        "Beverages": 0.94,
    },
    "HYD101": {
        "Packaged Food": 1.16, "Dairy & Chilled": 1.12, "Edible Oils": 1.12,
        "Apparel": 0.92,
    },
    "MAA101": {
        "Dairy & Chilled": 1.16, "Beverages": 1.12, "Food & Staples": 1.08,
        "Home Care": 0.94,
    },
}

BRANCH_WEEKEND_VISITOR_MULTIPLIERS = {
    "MUM101": 1.36,
    "DEL101": 1.28,
    "BLR101": 1.24,
    "PUN101": 1.30,
    "HYD101": 1.29,
    "MAA101": 1.32,
}
