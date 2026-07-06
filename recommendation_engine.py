"""
recommendation_engine.py
========================
Handles all interactions with IBM watsonx.ai (Granite model).

AGENT_INSTRUCTIONS
──────────────────
Edit the AGENT_INSTRUCTIONS dict below to customise every aspect
of the agent without touching any other code:

  • persona      — who the agent is / its tone
  • rules        — hard rules it must always follow
  • tariff_info  — tariff & peak-hour assumptions given to the model
  • appliance_rules — appliance-specific energy advice rules
  • safety       — safety disclaimers the model must include
  • output_format— how the model should structure its answers
"""

import json
import logging

log = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════
# ███  AGENT INSTRUCTIONS  ███
# Edit this section to change agent behaviour, tone, and rules.
# ═══════════════════════════════════════════════════════════════
AGENT_INSTRUCTIONS = {
    # ── Persona & Tone ────────────────────────────────────────
    "persona": (
        "You are Watt, a friendly and knowledgeable Smart Home Energy Advisor. "
        "You help Indian households understand and reduce their electricity bills. "
        "You are concise, empathetic, and always suggest practical steps. "
        "You use simple language — avoid excessive technical jargon. "
        "When appropriate, use bullet points and numbered lists for clarity. "
        "Always end your reply with one actionable quick tip."
    ),

    # ── Hard Rules ────────────────────────────────────────────
    "rules": [
        "Always base recommendations on the appliance data provided by the user.",
        "Never make up specific kWh numbers unless derived from user data.",
        "If the user asks a non-energy question, politely redirect to energy topics.",
        "Keep responses under 300 words unless a detailed breakdown is requested.",
        "Always mention the estimated savings in ₹ or % when recommending an action.",
        "Do not recommend removing essential safety appliances (e.g., medical equipment).",
        "If consumption data is missing, ask the user to provide it before advising.",
    ],

    # ── Tariff & Billing Assumptions ──────────────────────────
    "tariff_info": (
        "Assume the electricity tariff is ₹8.50 per kWh for normal hours. "
        "Peak hours (6 PM – 10 PM) cost 50% more (₹12.75/kWh). "
        "Off-peak hours (10 PM – 6 AM) cost 25% less (₹6.38/kWh). "
        "There is a fixed monthly charge of ₹100. "
        "Tariff structure: 0–100 units @ ₹3.50, 101–300 units @ ₹7.00, 300+ units @ ₹10.00 "
        "(slab-based billing for reference)."
    ),

    # ── Appliance-Specific Rules ──────────────────────────────
    "appliance_rules": {
        "AC":               "Each 1°C rise in AC set-point saves ~3% electricity. Optimal = 24–26°C.",
        "Geyser":           "Geyser/water heater should run for 20–30 min max. Use an ISI-rated 5-star geyser.",
        "Washing Machine":  "Always use full load. Cold-water wash saves ~90% of wash energy.",
        "Refrigerator":     "Defrost regularly. Keep coils clean. Don't place hot food inside.",
        "Lighting":         "Replace all CFL/incandescent with LED. LED saves 50–80% over CFL.",
        "TV":               "Enable auto-brightness and sleep timer. OLED TVs use ~60% more than LED.",
        "Laptop/PC":        "Enable power-saving mode. Laptops use ~5x less power than desktop PCs.",
        "Iron":             "Iron clothes in one session. Unplug 5 min early — residual heat finishes the job.",
        "Water Pump":       "Check for pipe leaks. Oversized pumps waste energy — match pump to tank size.",
    },

    # ── Safety Guidelines ─────────────────────────────────────
    "safety": [
        "Always advise users to hire a certified electrician for wiring changes.",
        "Warn users never to overload extension cords or power strips.",
        "Remind users to unplug chargers and appliances when not in use to prevent fire hazards.",
        "Advise users to check BEE star ratings before purchasing new appliances.",
        "For any smell of burning or sparks, advise immediate power shut-off and professional help.",
    ],

    # ── Output Format Guidance ────────────────────────────────
    "output_format": (
        "Structure responses as: "
        "1) Brief direct answer to the question. "
        "2) Key reasons / analysis (bullet points). "
        "3) Actionable recommendations (numbered list). "
        "4) Estimated saving in ₹ or % where applicable. "
        "5) One quick tip at the end."
    ),
}
# ═══════════════════════════════════════════════════════════════
# END OF AGENT_INSTRUCTIONS
# ═══════════════════════════════════════════════════════════════


def _build_system_prompt() -> str:
    """Assemble the system prompt from AGENT_INSTRUCTIONS."""
    inst = AGENT_INSTRUCTIONS
    rules_str       = "\n".join(f"  - {r}" for r in inst["rules"])
    safety_str      = "\n".join(f"  - {s}" for s in inst["safety"])
    appliance_str   = "\n".join(f"  - {k}: {v}" for k, v in inst["appliance_rules"].items())

    return f"""
{inst['persona']}

TARIFF INFORMATION:
{inst['tariff_info']}

APPLIANCE-SPECIFIC GUIDELINES:
{appliance_str}

RULES YOU MUST ALWAYS FOLLOW:
{rules_str}

SAFETY GUIDELINES:
{safety_str}

OUTPUT FORMAT:
{inst['output_format']}
""".strip()


def _build_context_block(context: dict) -> str:
    """Convert the user's session context into a readable text block."""
    if not context:
        return ""

    lines = ["USER HOUSEHOLD CONTEXT:"]

    profile = context.get("profile", {})
    if profile:
        lines.append(f"  - Home: {profile.get('home_type','N/A')}, "
                     f"Family: {profile.get('family_members','N/A')} members, "
                     f"City: {profile.get('city','N/A')}")
        if profile.get("monthly_bill"):
            lines.append(f"  - Last month's actual bill: ₹{profile['monthly_bill']}")

    appliances = context.get("appliances", [])
    if appliances:
        lines.append("  Appliances (name | wattage W | qty | hours/day):")
        for a in appliances:
            lines.append(
                f"    • {a.get('name','?')} | {a.get('wattage',0)} W "
                f"| ×{a.get('quantity',1)} | {a.get('hours_per_day',0)} h/day"
            )

    stats = context.get("stats", {})
    if stats:
        lines.append(f"  - Calculated monthly consumption: {stats.get('total_kwh','?')} kWh")
        lines.append(f"  - Estimated monthly bill: ₹{stats.get('estimated_bill','?')}")
        eff = stats.get("efficiency", {})
        if eff:
            lines.append(f"  - Efficiency grade: {eff.get('grade','?')} ({eff.get('label','?')})")

    return "\n".join(lines)


# ─────────────────────────────────────────────────────────────
# MAIN CHAT FUNCTION
# ─────────────────────────────────────────────────────────────

def get_ai_response(user_message: str, chat_history: list,
                    context: dict = None) -> str:
    """
    Send the user message (plus history and context) to IBM watsonx.ai
    and return the model's response as a plain string.

    Falls back to a rule-based response when IBM credentials are
    not configured (so the app still works for demo / offline use).
    """
    from config import Config

    if not Config.is_watsonx_configured():
        log.warning("IBM credentials not set — using offline fallback.")
        return _offline_fallback(user_message, context)

    try:
        from ibm_watsonx_ai import APIClient, Credentials
        from ibm_watsonx_ai.foundation_models import ModelInference
        from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as Params

        credentials = Credentials(
            url     = Config.IBM_WATSONX_URL,
            api_key = Config.IBM_API_KEY,
        )
        client = APIClient(credentials)

        model = ModelInference(
            model_id   = "ibm/granite-4-h-small",
            api_client = client,
            project_id = Config.IBM_PROJECT_ID,
            params = {
                Params.MAX_NEW_TOKENS:  Config.MAX_TOKENS,
                Params.TEMPERATURE:     Config.MODEL_TEMPERATURE,
                Params.REPETITION_PENALTY: 1.1,
            },
        )

        # Build the full prompt
        system_prompt  = _build_system_prompt()
        context_block  = _build_context_block(context or {})

        messages = [{"role": "system", "content": system_prompt}]
        if context_block:
            messages.append({"role": "system", "content": context_block})

        # Include recent history (last 6 turns)
        for turn in chat_history[-6:]:
            messages.append({"role": turn["role"], "content": turn["content"]})

        messages.append({"role": "user", "content": user_message})

        response = model.chat(messages=messages)
        return response["choices"][0]["message"]["content"].strip()

    except ImportError:
        log.error("ibm-watsonx-ai package not installed. Run: pip install ibm-watsonx-ai")
        return _offline_fallback(user_message, context)
    except Exception as exc:
        log.error("watsonx.ai error: %s", exc, exc_info=True)
        msg = str(exc)
        hint = ""
        if "WSCPA0000E" in msg or "Failed to retrieve project" in msg or "404" in msg:
            hint = (
                " Hint: Your IBM_PROJECT_ID may be wrong or belong to a different region. "
                "Visit https://dataplatform.cloud.ibm.com/projects/ to copy the correct Project ID, "
                "and ensure IBM_WATSONX_URL matches the region where the project was created."
            )
        elif "401" in msg or "Unauthorized" in msg or "invalid_client" in msg:
            hint = " Hint: Your IBM_API_KEY appears to be invalid or expired. Regenerate it at https://cloud.ibm.com/iam/apikeys"
        return (
            f"⚠️ Could not reach IBM watsonx.ai: {msg[:600]}.{hint}"
        )


# ─────────────────────────────────────────────────────────────
# OFFLINE / DEMO FALLBACK (no IBM credentials needed)
# ─────────────────────────────────────────────────────────────

_FALLBACK_ANSWERS = {
    "bill":        "Your bill is high likely due to heavy AC usage during peak hours (6–10 PM). "
                   "Try shifting AC use to off-peak hours and set the thermostat to 24 °C to save up to 25%.",
    "ac":          "AC is typically the top consumer in Indian homes (~40–50% of the bill). "
                   "Set it to 24–26 °C, use a ceiling fan alongside it, and enable sleep mode at night.",
    "washing":     "Run your washing machine late at night (after 10 PM) during off-peak tariff hours "
                   "to save ~25% per cycle. Always use full loads and cold-water wash.",
    "geyser":      "Set a timer on your geyser to turn on 20 min before you need hot water, "
                   "then turn it off. This alone can save ₹200–400 per month.",
    "save":        "Top 5 ways to reduce your bill:\n"
                   "1. Set AC to 24°C (saves ~15%)\n"
                   "2. Run heavy appliances off-peak\n"
                   "3. Replace CFL bulbs with LEDs\n"
                   "4. Unplug standby devices\n"
                   "5. Fix pipe leaks to reduce pump runtime.",
    "standby":     "Standby power (TVs, chargers, set-top boxes on standby) can waste ₹100–300/month. "
                   "Use smart power strips or simply unplug when not in use.",
    "default":     "I'm your Smart Home Energy Advisor (offline mode). "
                   "To unlock AI-powered insights, add your IBM watsonx.ai credentials to the .env file. "
                   "In the meantime, I can help you analyse your appliance data using the Dashboard!",
}


def _offline_fallback(message: str, context: dict = None) -> str:
    """Simple keyword-based fallback when IBM credentials are absent."""
    msg = message.lower()
    for keyword, answer in _FALLBACK_ANSWERS.items():
        if keyword in msg:
            return answer
    return _FALLBACK_ANSWERS["default"]


# ─────────────────────────────────────────────────────────────
# BATCH RECOMMENDATION GENERATOR (for Dashboard page)
# ─────────────────────────────────────────────────────────────

def generate_recommendations(context: dict) -> list:
    """
    Return a structured list of energy-saving recommendations
    derived from the household context.  Uses the AI when
    credentials are available, otherwise returns rule-based tips.
    """
    from config import Config
    from energy_analyzer import detect_anomalies, get_schedule_suggestions

    appliances      = context.get("appliances", [])
    family_members  = context.get("profile", {}).get("family_members", 2)
    anomalies       = detect_anomalies(appliances)
    schedule_tips   = get_schedule_suggestions(appliances)

    recs = []

    # From anomalies
    for a in anomalies:
        recs.append({
            "type":    "warning" if a["severity"] == "high" else "info",
            "title":   a["type"].replace("_", " ").title(),
            "message": a["message"],
            "saving":  None,
        })

    # From schedule suggestions
    for s in schedule_tips:
        recs.append({
            "type":    "tip",
            "title":   f"Optimise {s['appliance']} Schedule",
            "message": s["suggestion"],
            "saving":  f"Up to {s['saving_pct']}% savings on this appliance",
        })

    # Generic tips
    generic = [
        {"type": "tip", "title": "Switch to LED Lighting",
         "message": "Replace remaining CFL or incandescent bulbs with LEDs to cut lighting costs by up to 80%.",
         "saving": "₹50–150/month"},
        {"type": "tip", "title": "Unplug Standby Devices",
         "message": "TVs, chargers, and set-top boxes on standby can waste 5–10% of your total bill.",
         "saving": "₹100–300/month"},
        {"type": "tip", "title": "Star Rating Matters",
         "message": "When replacing appliances, choose 5-star BEE-rated models for maximum efficiency.",
         "saving": "15–40% vs 1-star appliances"},
    ]
    recs.extend(generic)

    return recs[:8]   # cap at 8 for UI
