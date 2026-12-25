import json
import os 
from dotenv import load_dotenv
from source import get_week
from trmnl import send

BASE_URL = "https://bakalari.spssol.cz/bakaweb/Timetable/Public"

# Load variables from the .env file
load_dotenv()

days = get_week(BASE_URL, "39", ["1"])
webhook_url = os.environ.get("TRMNL_WEBHOOK")

if webhook_url:
    send(webhook_url, days)
    print("Sent", len(days), "days")
else:
    # No webhook yet, just show the data
    print(json.dumps(days, indent = 2, ensure_ascii = False))

    