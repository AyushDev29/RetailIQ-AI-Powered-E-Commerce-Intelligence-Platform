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
