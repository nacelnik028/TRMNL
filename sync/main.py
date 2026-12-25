import json
import os 
from dotenv import load_dotenv
from source import get_class_id, get_grade, get_week
from trmnl import send

BASE_URL = "https://bakalari.spssol.cz/bakaweb/Timetable/Public"

# Load variables from the .env file
load_dotenv()

# "{rocnik}.D" -> "2.D"
grade = get_grade(int(os.environ["ROK_NASTUPU"]))
class_name = os.environ["TRIDA"].format(rocnik = grade)
groups = os.environ["SKUPINA"].split(",")

class_id = get_class_id(BASE_URL, class_name)
print("Class", class_name, "has ID", class_id)

data = get_week(BASE_URL, class_id, groups)
webhook_url = os.environ.get("TRMNL_WEBHOOK")

if webhook_url:
    send(webhook_url, data)
    print("Sent", len(data["days"]), "days")
else:
    # No webhook yet, just show the data
    print(json.dumps(data, indent=2, ensure_ascii=False))

    

