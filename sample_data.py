"""
sample_data.py
==============
Predefined appliance catalogue and demo household profiles used
when the user has not entered their own data yet.  These values
are also used by the Appliance-Usage Tracker as convenient
starting defaults.
"""

# ─────────────────────────────────────────────────
# APPLIANCE CATALOGUE
# Each entry: name, typical wattage (W), category
# ─────────────────────────────────────────────────
APPLIANCE_CATALOGUE = [
    {"id": "ac",          "name": "Air Conditioner (1.5 Ton)",  "wattage": 1500, "category": "Cooling"},
    {"id": "ac_2t",       "name": "Air Conditioner (2 Ton)",    "wattage": 2000, "category": "Cooling"},
    {"id": "fan",         "name": "Ceiling Fan",                "wattage": 75,   "category": "Cooling"},
    {"id": "fridge",      "name": "Refrigerator (250L)",        "wattage": 150,  "category": "Kitchen"},
    {"id": "fridge_lg",   "name": "Refrigerator (400L)",        "wattage": 200,  "category": "Kitchen"},
    {"id": "microwave",   "name": "Microwave Oven",             "wattage": 1200, "category": "Kitchen"},
    {"id": "mixer",       "name": "Mixer / Grinder",            "wattage": 750,  "category": "Kitchen"},
    {"id": "toaster",     "name": "Toaster / OTG",              "wattage": 1000, "category": "Kitchen"},
    {"id": "induction",   "name": "Induction Cooktop",          "wattage": 2000, "category": "Kitchen"},
    {"id": "washing",     "name": "Washing Machine",            "wattage": 500,  "category": "Laundry"},
    {"id": "dryer",       "name": "Clothes Dryer",              "wattage": 2500, "category": "Laundry"},
    {"id": "iron",        "name": "Clothes Iron",               "wattage": 1000, "category": "Laundry"},
    {"id": "geyser",      "name": "Water Geyser / Heater",      "wattage": 2000, "category": "Heating"},
    {"id": "heater",      "name": "Room Heater",                "wattage": 2000, "category": "Heating"},
    {"id": "pump",        "name": "Water Pump (0.5 HP)",        "wattage": 373,  "category": "Utilities"},
    {"id": "pump_1hp",    "name": "Water Pump (1 HP)",          "wattage": 746,  "category": "Utilities"},
    {"id": "tv_led",      "name": "LED TV (43 inch)",           "wattage": 80,   "category": "Entertainment"},
    {"id": "tv_oled",     "name": "OLED TV (55 inch)",          "wattage": 130,  "category": "Entertainment"},
    {"id": "laptop",      "name": "Laptop",                     "wattage": 65,   "category": "Electronics"},
    {"id": "desktop",     "name": "Desktop PC",                 "wattage": 300,  "category": "Electronics"},
    {"id": "phone_chg",   "name": "Smartphone Charger",         "wattage": 20,   "category": "Electronics"},
    {"id": "wifi",        "name": "Wi-Fi Router",               "wattage": 15,   "category": "Electronics"},
    {"id": "cfl_bulb",    "name": "CFL Bulb (23W)",             "wattage": 23,   "category": "Lighting"},
    {"id": "led_bulb",    "name": "LED Bulb (9W)",              "wattage": 9,    "category": "Lighting"},
    {"id": "tube_light",  "name": "Tube Light (40W)",           "wattage": 40,   "category": "Lighting"},
    {"id": "exhaust",     "name": "Exhaust Fan",                "wattage": 35,   "category": "Ventilation"},
    {"id": "vacuum",      "name": "Vacuum Cleaner",             "wattage": 1400, "category": "Cleaning"},
    {"id": "dishwasher",  "name": "Dishwasher",                 "wattage": 1800, "category": "Kitchen"},
]

# Grouped by category for UI display
CATEGORIES = sorted(set(a["category"] for a in APPLIANCE_CATALOGUE))

# ─────────────────────────────────────────────────
# DEMO HOUSEHOLD PROFILE
# Used when running the app for the first time or
# clicking "Load Demo Data" in the UI.
# ─────────────────────────────────────────────────
DEMO_PROFILE = {
    "name":           "Demo Household",
    "family_members": 4,
    "home_type":      "3BHK Apartment",
    "city":           "Mumbai",
    "monthly_bill":   2800,   # last month's bill in currency units
    "appliances": [
        {"id": "ac",        "name": "Air Conditioner (1.5 Ton)", "wattage": 1500, "quantity": 2, "hours_per_day": 8,  "category": "Cooling"},
        {"id": "fridge",    "name": "Refrigerator (250L)",       "wattage": 150,  "quantity": 1, "hours_per_day": 24, "category": "Kitchen"},
        {"id": "washing",   "name": "Washing Machine",           "wattage": 500,  "quantity": 1, "hours_per_day": 1,  "category": "Laundry"},
        {"id": "geyser",    "name": "Water Geyser / Heater",     "wattage": 2000, "quantity": 1, "hours_per_day": 1,  "category": "Heating"},
        {"id": "tv_led",    "name": "LED TV (43 inch)",          "wattage": 80,   "quantity": 2, "hours_per_day": 6,  "category": "Entertainment"},
        {"id": "laptop",    "name": "Laptop",                    "wattage": 65,   "quantity": 2, "hours_per_day": 8,  "category": "Electronics"},
        {"id": "fan",       "name": "Ceiling Fan",               "wattage": 75,   "quantity": 4, "hours_per_day": 12, "category": "Cooling"},
        {"id": "led_bulb",  "name": "LED Bulb (9W)",             "wattage": 9,    "quantity": 10,"hours_per_day": 6,  "category": "Lighting"},
        {"id": "microwave", "name": "Microwave Oven",            "wattage": 1200, "quantity": 1, "hours_per_day": 0.5,"category": "Kitchen"},
        {"id": "pump",      "name": "Water Pump (0.5 HP)",       "wattage": 373,  "quantity": 1, "hours_per_day": 1,  "category": "Utilities"},
        {"id": "wifi",      "name": "Wi-Fi Router",              "wattage": 15,   "quantity": 1, "hours_per_day": 24, "category": "Electronics"},
    ],
    "peak_hours":     {"start": 18, "end": 22},   # 6 PM – 10 PM
    "off_peak_hours": {"start": 22, "end": 6},    # 10 PM – 6 AM
}

# Monthly usage simulation data (kWh per day) for charts
MONTHLY_USAGE_DATA = {
    "labels": [
        "Jan","Feb","Mar","Apr","May","Jun",
        "Jul","Aug","Sep","Oct","Nov","Dec"
    ],
    "consumption_kwh": [280, 265, 290, 310, 380, 420, 450, 440, 390, 330, 295, 300],
    "bill_amount":     [2380,2252,2465,2635,3230,3570,3825,3740,3315,2805,2507,2550],
}

# Daily usage simulation (kWh per hour) for last 24 hours
DAILY_USAGE_HOURLY = [
    0.8, 0.6, 0.5, 0.5, 0.6, 0.9,   # 00–05
    1.2, 1.8, 2.1, 1.5, 1.2, 1.4,   # 06–11
    1.6, 1.5, 1.3, 1.4, 1.6, 2.2,   # 12–17
    3.1, 3.5, 3.8, 3.2, 2.5, 1.8,   # 18–23
]
