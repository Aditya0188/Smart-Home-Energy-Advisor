"""
list_models.py
==============
Run this script once to see every model available in your watsonx.ai
environment, filtered to chat/instruct-capable ones.

Usage:
    cd smart_home_energy_advisor
    python list_models.py
"""

import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

api_key = os.getenv("IBM_API_KEY", "").strip()
url     = os.getenv("IBM_WATSONX_URL", "").strip()
project = os.getenv("IBM_PROJECT_ID", "").strip()

if not api_key or not url:
    print("ERROR: IBM_API_KEY and IBM_WATSONX_URL must be set in your .env file.")
    raise SystemExit(1)

from ibm_watsonx_ai import APIClient, Credentials

client = APIClient(Credentials(url=url, api_key=api_key))

print(f"\nFetching models from: {url}\n")
print("=" * 60)

all_models = client.foundation_models.get_model_specs()
specs = all_models.get("resources", [])

chat_models   = []
other_models  = []

for m in specs:
    mid   = m.get("model_id", "")
    funcs = [f.get("id", "") for f in m.get("functions", [])]
    if "text_chat" in funcs or "text_generation" in funcs:
        chat_models.append((mid, funcs))
    else:
        other_models.append((mid, funcs))

print(f"[CHAT] Chat / Instruct models ({len(chat_models)} found):")
for mid, funcs in sorted(chat_models):
    print(f"   {mid:55s}  {funcs}")

print(f"\n── Other models ({len(other_models)}) ──")
for mid, funcs in sorted(other_models):
    print(f"   {mid:55s}  {funcs}")

print("\n" + "=" * 60)
print("Use one of the ✅ models as model_id in recommendation_engine.py")
