"""
bill_calculator.py
==================
Pure Python utilities for electricity-bill calculations.
No external dependencies — easy to unit-test in isolation.
"""

from config import Config


# ─────────────────────────────────────────────────────────────
# APPLIANCE-LEVEL CALCULATION
# ─────────────────────────────────────────────────────────────

def appliance_daily_kwh(wattage: float, hours: float, quantity: int = 1) -> float:
    """Return kWh consumed by one appliance type per day."""
    return (wattage * hours * quantity) / 1000.0


def appliance_monthly_kwh(wattage: float, hours: float,
                          quantity: int = 1, days: int = 30) -> float:
    """Return kWh consumed by one appliance type over `days` days."""
    return appliance_daily_kwh(wattage, hours, quantity) * days


# ─────────────────────────────────────────────────────────────
# HOUSEHOLD-LEVEL CALCULATION
# ─────────────────────────────────────────────────────────────

def calculate_total_monthly_kwh(appliances: list, days: int = 30) -> float:
    """
    Given a list of appliance dicts with keys
      { wattage, hours_per_day, quantity }
    return total household kWh for the month.
    """
    total = 0.0
    for app in appliances:
        total += appliance_monthly_kwh(
            wattage  = float(app.get("wattage", 0)),
            hours    = float(app.get("hours_per_day", 0)),
            quantity = int(app.get("quantity", 1)),
            days     = days,
        )
    return round(total, 2)


def calculate_bill(
    total_kwh:    float,
    peak_kwh:     float     = 0.0,
    off_peak_kwh: float     = 0.0,
    tariff_rate:  float     = None,
    fixed_charge: float     = None,
) -> dict:
    """
    Compute itemised electricity bill.

    Parameters
    ----------
    total_kwh    : total consumption for the period
    peak_kwh     : portion consumed during peak hours
    off_peak_kwh : portion consumed during off-peak hours
    tariff_rate  : cost per kWh (defaults to Config value)
    fixed_charge : fixed monthly service charge

    Returns a dict with cost components.
    """
    rate   = tariff_rate  if tariff_rate  is not None else Config.TARIFF_RATE
    fixed  = fixed_charge if fixed_charge is not None else Config.FIXED_CHARGE

    normal_kwh = total_kwh - peak_kwh - off_peak_kwh
    if normal_kwh < 0:
        normal_kwh = 0.0

    normal_cost   = normal_kwh   * rate
    peak_cost     = peak_kwh     * rate * Config.PEAK_MULTIPLIER
    off_peak_cost = off_peak_kwh * rate * Config.OFF_PEAK_MULTIPLIER
    energy_cost   = normal_cost + peak_cost + off_peak_cost
    total_cost    = energy_cost + fixed

    return {
        "total_kwh":       round(total_kwh, 2),
        "peak_kwh":        round(peak_kwh, 2),
        "off_peak_kwh":    round(off_peak_kwh, 2),
        "normal_kwh":      round(normal_kwh, 2),
        "tariff_rate":     rate,
        "normal_cost":     round(normal_cost, 2),
        "peak_cost":       round(peak_cost, 2),
        "off_peak_cost":   round(off_peak_cost, 2),
        "energy_cost":     round(energy_cost, 2),
        "fixed_charge":    round(fixed, 2),
        "total_cost":      round(total_cost, 2),
        "currency":        Config.CURRENCY_SYMBOL,
    }


# ─────────────────────────────────────────────────────────────
# APPLIANCE BREAKDOWN (for charts / tables)
# ─────────────────────────────────────────────────────────────

def get_appliance_breakdown(appliances: list, days: int = 30) -> list:
    """
    Return a sorted list of appliance dicts enriched with:
      monthly_kwh, monthly_cost, percentage_of_total
    """
    total_kwh = calculate_total_monthly_kwh(appliances, days)
    breakdown = []
    for app in appliances:
        kwh  = appliance_monthly_kwh(
            float(app.get("wattage", 0)),
            float(app.get("hours_per_day", 0)),
            int(app.get("quantity", 1)),
            days,
        )
        cost = kwh * Config.TARIFF_RATE
        pct  = (kwh / total_kwh * 100) if total_kwh > 0 else 0
        breakdown.append({
            **app,
            "monthly_kwh":  round(kwh, 2),
            "monthly_cost": round(cost, 2),
            "percentage":   round(pct, 1),
        })

    return sorted(breakdown, key=lambda x: x["monthly_kwh"], reverse=True)


def estimate_peak_off_peak_split(appliances: list,
                                 peak_start: int = 18, peak_end: int = 22,
                                 days: int = 30) -> tuple[float, float]:
    """
    Naively estimate peak vs off-peak kWh based on usage hours.
    Returns (peak_kwh, off_peak_kwh).
    """
    peak_hours    = peak_end - peak_start          # e.g. 4 h
    off_peak_hrs  = (24 - (peak_end - peak_start)) // 3   # rough off-peak window
    total_kwh     = calculate_total_monthly_kwh(appliances, days)
    peak_fraction = peak_hours / 24
    off_fraction  = off_peak_hrs / 24
    return (round(total_kwh * peak_fraction, 2),
            round(total_kwh * off_fraction, 2))
