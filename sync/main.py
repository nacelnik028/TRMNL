# Download the timetable of one class and send it to the TRMNL display
# Runs every 30 minutes on GitHub Actions, see .github/workflows/schedule.yml
import json
import os 
from dotenv import load_dotenv
from source import get_class_id, get_grade, get_week
from trmnl import send

# Public timetable of the school, no login needed
BASE_URL = "https://bakalari.spssol.cz/bakaweb/Timetable/Public"

# Load variables from the .env file
# There is no .env on GitHub, the workflow sets the variables instead
load_dotenv()

# Count the grade from the year we started, so it does not need a change every year
grade = get_grade(int(os.environ["ROK_NASTUPU"]))

# "{rocnik}.D" -> "2.D"
class_name = os.environ["TRIDA"].format(rocnik = grade)

# "1,2" -> ["1", "2"]
groups = os.environ["SKUPINA"].split(",")

# The timetable URL needs the class ID, not its name
class_id = get_class_id(BASE_URL, class_name)
print("Class", class_name, "has ID", class_id)

# Lessons, changes and events for this week (next week on weekends)
data = get_week(BASE_URL, class_id, groups)

# Secret URL of the plugin, .get() returns None when it is not set
webhook_url = os.environ.get("TRMNL_WEBHOOK")

if webhook_url:
    # TRMNL puts the data into plugin/src/full.liquid
    send(webhook_url, data)
    print("Sent", len(data["days"]), "days")
else:
    # No webhook yet, just show the data
    # ensure_ascii=False keeps Czech letters readable
    print(json.dumps(data, indent=2, ensure_ascii=False))

    

