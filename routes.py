"""
routes.py
=========
All Flask route handlers.  Each route is thin — it delegates heavy
lifting to energy_analyzer, bill_calculator, and recommendation_engine.
"""

import json
import logging
from flask import (
    Blueprint, render_template, request, session,
    jsonify, redirect, url_for, flash,
)
from sample_data     import DEMO_PROFILE, APPLIANCE_CATALOGUE, MONTHLY_USAGE_DATA, DAILY_USAGE_HOURLY, CATEGORIES
from bill_calculator import (
    calculate_total_monthly_kwh, calculate_bill,
    get_appliance_breakdown, estimate_peak_off_peak_split,
)
from energy_analyzer import (
    get_dashboard_stats, detect_anomalies,
    get_schedule_suggestions, get_category_summary,
    compute_efficiency_score,
)
from recommendation_engine import get_ai_response, generate_recommendations
from config import Config

log = logging.getLogger(__name__)

bp = Blueprint("main", __name__)

# ─────────────────────────────────────────────────────────────
# HELPER — get or initialise session data
# ─────────────────────────────────────────────────────────────

def _session_profile() -> dict:
    if "profile" not in session:
        session["profile"] = {
            "name":           "My Home",
            "family_members": 2,
            "home_type":      "2BHK Apartment",
            "city":           "",
            "monthly_bill":   None,
        }
    return session["profile"]


def _session_appliances() -> list:
    if "appliances" not in session:
        session["appliances"] = []
    return session["appliances"]


def _session_chat() -> list:
    if "chat_history" not in session:
        session["chat_history"] = []
    return session["chat_history"]


def _build_context() -> dict:
    appliances     = _session_appliances()
    profile        = _session_profile()
    stats          = get_dashboard_stats(appliances, profile.get("family_members", 2)) if appliances else {}
    return {"profile": profile, "appliances": appliances, "stats": stats}


# ─────────────────────────────────────────────────────────────
# HOME
# ─────────────────────────────────────────────────────────────

@bp.route("/")
def index():
    return render_template("index.html")


# ─────────────────────────────────────────────────────────────
# CHAT
# ─────────────────────────────────────────────────────────────

@bp.route("/chat")
def chat():
    chat_history = _session_chat()
    return render_template(
        "chat.html",
        chat_history=chat_history,
        has_appliances=bool(_session_appliances()),
        watsonx_active=Config.is_watsonx_configured(),
    )


@bp.route("/chat/send", methods=["POST"])
def chat_send():
    data    = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()

    if not message:
        return jsonify({"error": "Empty message"}), 400

    chat_history = _session_chat()
    context      = _build_context()

    # Get AI / fallback response
    reply = get_ai_response(message, chat_history, context)

    # Persist to session
    chat_history.append({"role": "user",      "content": message})
    chat_history.append({"role": "assistant", "content": reply})
    session["chat_history"] = chat_history[-30:]   # keep last 30 messages
    session.modified = True

    return jsonify({"reply": reply})


@bp.route("/chat/clear", methods=["POST"])
def chat_clear():
    session.pop("chat_history", None)
    return jsonify({"status": "ok"})


# ─────────────────────────────────────────────────────────────
# DASHBOARD
# ─────────────────────────────────────────────────────────────

@bp.route("/dashboard")
def dashboard():
    appliances = _session_appliances()
    profile    = _session_profile()

    if not appliances:
        # Show demo data so there's always something to display
        appliances = DEMO_PROFILE["appliances"]
        is_demo    = True
    else:
        is_demo    = False

    stats        = get_dashboard_stats(appliances, profile.get("family_members", 2))
    breakdown    = get_appliance_breakdown(appliances)
    categories   = get_category_summary(appliances)
    anomalies    = detect_anomalies(appliances, profile.get("monthly_bill"))
    schedule     = get_schedule_suggestions(appliances)
    recs         = generate_recommendations({"profile": profile, "appliances": appliances, "stats": stats})

    peak_kwh, off_peak_kwh = estimate_peak_off_peak_split(appliances)
    bill = calculate_bill(stats["total_kwh"], peak_kwh, off_peak_kwh)

    return render_template(
        "dashboard.html",
        stats        = stats,
        bill         = bill,
        breakdown    = breakdown,
        categories   = categories,
        anomalies    = anomalies,
        schedule     = schedule,
        recs         = recs,
        monthly_data = MONTHLY_USAGE_DATA,
        hourly_data  = DAILY_USAGE_HOURLY,
        profile      = profile,
        is_demo      = is_demo,
        currency     = Config.CURRENCY_SYMBOL,
    )


# ─────────────────────────────────────────────────────────────
# APPLIANCE TRACKER
# ─────────────────────────────────────────────────────────────

@bp.route("/appliances")
def appliances():
    current     = _session_appliances()
    profile     = _session_profile()
    return render_template(
        "appliances.html",
        appliances  = current,
        catalogue   = APPLIANCE_CATALOGUE,
        categories  = CATEGORIES,
        profile     = profile,
        currency    = Config.CURRENCY_SYMBOL,
        tariff_rate = Config.TARIFF_RATE,
    )


@bp.route("/appliances/add", methods=["POST"])
def appliance_add():
    form = request.get_json(silent=True) or {}
    required = ["name", "wattage", "quantity", "hours_per_day"]
    for field in required:
        if not form.get(field):
            return jsonify({"error": f"Missing field: {field}"}), 400

    entry = {
        "id":           form.get("id", form["name"].lower().replace(" ", "_")),
        "name":         form["name"],
        "wattage":      float(form["wattage"]),
        "quantity":     int(form["quantity"]),
        "hours_per_day":float(form["hours_per_day"]),
        "category":     form.get("category", "Other"),
    }
    apps = _session_appliances()
    apps.append(entry)
    session["appliances"] = apps
    session.modified      = True
    return jsonify({"status": "ok", "count": len(apps)})


@bp.route("/appliances/remove/<int:idx>", methods=["DELETE"])
def appliance_remove(idx):
    apps = _session_appliances()
    if 0 <= idx < len(apps):
        apps.pop(idx)
        session["appliances"] = apps
        session.modified      = True
        return jsonify({"status": "ok"})
    return jsonify({"error": "Invalid index"}), 400


@bp.route("/appliances/clear", methods=["POST"])
def appliances_clear():
    session.pop("appliances", None)
    session.modified = True
    return jsonify({"status": "ok"})


@bp.route("/appliances/load-demo", methods=["POST"])
def load_demo():
    session["appliances"] = DEMO_PROFILE["appliances"]
    session["profile"]    = {
        "name":           DEMO_PROFILE["name"],
        "family_members": DEMO_PROFILE["family_members"],
        "home_type":      DEMO_PROFILE["home_type"],
        "city":           DEMO_PROFILE["city"],
        "monthly_bill":   DEMO_PROFILE["monthly_bill"],
    }
    session.modified = True
    return jsonify({"status": "ok", "count": len(DEMO_PROFILE["appliances"])})


# ─────────────────────────────────────────────────────────────
# PROFILE
# ─────────────────────────────────────────────────────────────

@bp.route("/profile/update", methods=["POST"])
def profile_update():
    data = request.get_json(silent=True) or {}
    profile = _session_profile()
    profile.update({
        "name":           data.get("name",           profile["name"]),
        "family_members": int(data.get("family_members", profile["family_members"])),
        "home_type":      data.get("home_type",      profile["home_type"]),
        "city":           data.get("city",            profile.get("city", "")),
        "monthly_bill":   float(data["monthly_bill"]) if data.get("monthly_bill") else None,
    })
    session["profile"] = profile
    session.modified   = True
    return jsonify({"status": "ok", "profile": profile})


# ─────────────────────────────────────────────────────────────
# BILL ESTIMATE  (API endpoint for live calculation)
# ─────────────────────────────────────────────────────────────

@bp.route("/api/bill-estimate", methods=["POST"])
def api_bill_estimate():
    data       = request.get_json(silent=True) or {}
    appliances = data.get("appliances") or _session_appliances()

    if not appliances:
        return jsonify({"error": "No appliance data provided"}), 400

    total_kwh               = calculate_total_monthly_kwh(appliances)
    peak_kwh, off_peak_kwh  = estimate_peak_off_peak_split(appliances)
    bill                    = calculate_bill(total_kwh, peak_kwh, off_peak_kwh)
    breakdown               = get_appliance_breakdown(appliances)

    return jsonify({
        "bill":      bill,
        "breakdown": breakdown,
    })


# ─────────────────────────────────────────────────────────────
# SESSION RESET
# ─────────────────────────────────────────────────────────────

@bp.route("/reset")
def reset():
    session.clear()
    flash("Session cleared. Starting fresh!", "info")
    return redirect(url_for("main.index"))
