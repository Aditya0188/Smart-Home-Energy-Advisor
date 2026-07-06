"""
energy_analyzer.py
==================
Stateless utilities that turn raw appliance data into insights:
  - identify the top energy consumers
  - detect anomalous usage patterns
  - generate schedule optimisation suggestions
  - compute efficiency score
"""

from bill_calculator import (
    get_appliance_breakdown,
    calculate_total_monthly_kwh,
    appliance_monthly_kwh,
)


# ─────────────────────────────────────────────────────────────
# EFFICIENCY SCORE  (0 – 100, higher = better)
# ─────────────────────────────────────────────────────────────

def compute_efficiency_score(appliances: list, family_members: int = 1) -> dict:
    """
    Assign an energy-efficiency score and grade to the household.
    Benchmarks are rough per-capita monthly kWh targets.
    """
    total_kwh   = calculate_total_monthly_kwh(appliances)
    per_capita  = total_kwh / max(family_members, 1)

    # Benchmarks (kWh/person/month)
    EXCELLENT   = 80
    GOOD        = 120
    AVERAGE     = 180
    POOR        = 250

    if per_capita <= EXCELLENT:
        score, grade, label = 95, "A+", "Excellent"
    elif per_capita <= GOOD:
        score, grade, label = 80, "A",  "Good"
    elif per_capita <= AVERAGE:
        score, grade, label = 65, "B",  "Average"
    elif per_capita <= POOR:
        score, grade, label = 45, "C",  "Below Average"
    else:
        score, grade, label = 25, "D",  "Poor"

    return {
        "score":       score,
        "grade":       grade,
        "label":       label,
        "total_kwh":   round(total_kwh, 2),
        "per_capita":  round(per_capita, 2),
    }


# ─────────────────────────────────────────────────────────────
# TOP CONSUMERS
# ─────────────────────────────────────────────────────────────

def get_top_consumers(appliances: list, top_n: int = 5) -> list:
    """Return the top N appliances by monthly kWh consumption."""
    breakdown = get_appliance_breakdown(appliances)
    return breakdown[:top_n]


# ─────────────────────────────────────────────────────────────
# ANOMALY / SPIKE DETECTION
# ─────────────────────────────────────────────────────────────

def detect_anomalies(appliances: list, previous_monthly_kwh: float = None) -> list:
    """
    Flag appliances or conditions that are outside normal ranges.
    Returns a list of anomaly dicts { type, message, severity }.
    """
    anomalies = []
    breakdown = get_appliance_breakdown(appliances)

    # 1) Single appliance consuming > 40% of total
    for app in breakdown:
        if app["percentage"] > 40:
            anomalies.append({
                "type":     "high_share",
                "message":  f"'{app['name']}' alone uses {app['percentage']}% of your total power.",
                "severity": "high",
            })

    # 2) AC running > 12 hours/day
    for app in appliances:
        if "condition" in app.get("id", "").lower() or "ac" in app.get("id", "").lower():
            if float(app.get("hours_per_day", 0)) > 12:
                anomalies.append({
                    "type":     "ac_overuse",
                    "message":  f"AC '{app['name']}' is running {app['hours_per_day']} h/day — consider setting to 24–26 °C and using a timer.",
                    "severity": "medium",
                })

    # 3) Geyser running > 2 hours/day
    for app in appliances:
        if "geyser" in app.get("id", "").lower() or "heater" in app.get("name", "").lower():
            if float(app.get("hours_per_day", 0)) > 2:
                anomalies.append({
                    "type":     "geyser_overuse",
                    "message":  f"Water heater '{app['name']}' runs {app['hours_per_day']} h/day. Limit to 30–45 min for typical households.",
                    "severity": "medium",
                })

    # 4) Month-over-month spike > 20%
    if previous_monthly_kwh:
        current = calculate_total_monthly_kwh(appliances)
        change  = ((current - previous_monthly_kwh) / previous_monthly_kwh) * 100
        if change > 20:
            anomalies.append({
                "type":     "monthly_spike",
                "message":  f"Consumption jumped {change:.1f}% compared to last month — check for new appliances or leaks.",
                "severity": "high",
            })

    return anomalies


# ─────────────────────────────────────────────────────────────
# SCHEDULE OPTIMISATION SUGGESTIONS
# ─────────────────────────────────────────────────────────────

SCHEDULE_SUGGESTIONS = {
    "washing": {
        "appliance": "Washing Machine",
        "suggestion": "Run during off-peak hours (10 PM – 6 AM) to save ~25% on wash cycle cost.",
        "saving_pct": 25,
    },
    "dishwasher": {
        "appliance": "Dishwasher",
        "suggestion": "Schedule dishwasher at night or early morning using the delayed-start feature.",
        "saving_pct": 25,
    },
    "iron": {
        "appliance": "Clothes Iron",
        "suggestion": "Iron clothes in bulk during off-peak hours instead of multiple short sessions.",
        "saving_pct": 20,
    },
    "geyser": {
        "appliance": "Water Geyser / Heater",
        "suggestion": "Turn on geyser only 20 min before use. Use a timer switch for automatic shut-off.",
        "saving_pct": 40,
    },
    "pump": {
        "appliance": "Water Pump",
        "suggestion": "Run water pump during off-peak early morning (5–7 AM) to avoid peak tariff.",
        "saving_pct": 20,
    },
    "ac": {
        "appliance": "Air Conditioner",
        "suggestion": "Set AC to 24–26 °C with ceiling fans on. Use sleep mode after midnight.",
        "saving_pct": 15,
    },
    "dryer": {
        "appliance": "Clothes Dryer",
        "suggestion": "Air-dry clothes when weather permits — dryers are the biggest power hogs.",
        "saving_pct": 100,
    },
}


def get_schedule_suggestions(appliances: list) -> list:
    """Match household appliances to known schedule optimisations."""
    suggestions = []
    for app in appliances:
        aid = app.get("id", "").lower()
        for key, tip in SCHEDULE_SUGGESTIONS.items():
            if key in aid:
                suggestions.append({**tip, "current_hours": app.get("hours_per_day", 0)})
                break
    return suggestions


# ─────────────────────────────────────────────────────────────
# CATEGORY-LEVEL SUMMARY
# ─────────────────────────────────────────────────────────────

def get_category_summary(appliances: list) -> list:
    """
    Aggregate monthly kWh by appliance category.
    Returns list sorted by descending consumption.
    """
    totals: dict = {}
    for app in appliances:
        cat  = app.get("category", "Other")
        kwh  = appliance_monthly_kwh(
            float(app.get("wattage", 0)),
            float(app.get("hours_per_day", 0)),
            int(app.get("quantity", 1)),
        )
        totals[cat] = totals.get(cat, 0.0) + kwh

    result = [{"category": k, "monthly_kwh": round(v, 2)}
              for k, v in totals.items()]
    return sorted(result, key=lambda x: x["monthly_kwh"], reverse=True)


# ─────────────────────────────────────────────────────────────
# QUICK STATS for Dashboard Cards
# ─────────────────────────────────────────────────────────────

def get_dashboard_stats(appliances: list, family_members: int = 1,
                        tariff_rate: float = None) -> dict:
    from config import Config
    rate         = tariff_rate or Config.TARIFF_RATE
    total_kwh    = calculate_total_monthly_kwh(appliances)
    daily_avg    = total_kwh / 30
    est_bill     = total_kwh * rate + Config.FIXED_CHARGE
    efficiency   = compute_efficiency_score(appliances, family_members)
    top5         = get_top_consumers(appliances)
    categories   = get_category_summary(appliances)

    return {
        "total_kwh":      round(total_kwh, 2),
        "daily_avg_kwh":  round(daily_avg, 2),
        "estimated_bill": round(est_bill, 2),
        "efficiency":     efficiency,
        "top_consumers":  top5,
        "category_data":  categories,
    }
