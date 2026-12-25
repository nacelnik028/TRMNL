import json
import re
from datetime import date, timedelta
import requests

def get_schedule(url):
    # Download the schedule from the given URL and return it as a JSON object
    response = requests.get(url, timeout = 15)
    response.raise_for_status()

    # Full page source as a single string 
    html = response.text

    # Find where the timetable data starts in the HTML source
    position = html.index("const timetableData")

    # Find the first { after that position
    start = html.index("{", position)

    # Extract the JSON data and decode it
    data, end = json.JSONDecoder().raw_decode(html[start:])

    return data

def is_mine(atom, groups):
    # Empty groups name means the whole class
    group = atom["GroupsNames"]
    return group == "" or group in groups

def get_my_lessons(day, groups):
    lessons = []

    # Hours in None on days off, so use an empty list instead
    for hour in day["Hours"] or []:
        has_practice = False 

        for atom in hour["Atoms"]:
            # Removed lesssons have None Instead of a group name 
            group = atom["GroupsNames"] or ""

            # Practice has groups D1, D2, D3, keep only one of them
            if group.startswith("D"):
                if not has_practice:
                    lessons.append(atom)
                    has_practice = True
            elif is_mine(atom, groups):
                lessons.append(atom)
    return lessons

def get_hour_numbers(data):
    # Map start time in minutes to lesson number
    numbers = {}

    for hour in data["Hours"]:
        # 8:00 -> 8 * 60 + 0 = 480 
        hours, minutes = hour["BeginTime"].split(":")
        begin = int(hours) * 60 + int(minutes)
        numbers[begin] = hour["Caption"]

    return numbers

def simplify(atom, numbers):
    room = atom["Room"]

    # Practice room depends on the group, so leave it empty 
    if atom["GroupsNames"].startswith("D"):
        room = ""

    return {
        "hour": numbers[atom["BeginTimeValue"]],
        "subject": atom["SubjectAbbrev"],
        "room": room,
        "changed": atom["HasChanged"],
        "cancelled": False,
    }

def get_day_lessons(day, regular_day, groups, numbers):
    # Day off has no lessons at all
    if day["DayOff"]:
        return []

    lessons = [simplify(atom, numbers) for atom in get_my_lessons(day, groups)]
    taken_hours = [lesson["hour"] for lesson in lessons]

    # Regular lesson with nothing in its place this week is cancelled
    cycle = get_cycle()
    for atom in get_my_lessons(regular_day, groups):
        # Skip lessons that belong to the other week (odd/even)
        if atom["CycleAbbreviations"] and cycle not in atom["CycleAbbreviations"]:
            continue
        lesson = simplify(atom, numbers)
        if lesson["hour"] not in taken_hours:
            lesson["cancelled"] = True
            lessons.append(lesson)

    # Sort by lesson number
    lessons.sort(key=lambda lesson: int(lesson["hour"]))
    return lessons

def get_term():
    # Monday is 0, Saturday is 6
    if date.today().weekday() >= 5:
        return "Next"

    return "Actual"

def get_cycle():
    day = date.today()

    # On weekends we show the next week
    if day.weekday() >= 5:
        day += timedelta(days=2)

    # Odd week is "L" (lichy), even week is "S" (sudy)
    week = day.isocalendar().week
    return "L" if week % 2 == 1 else "S"

def get_grade(start_year):
    # School year starts in September
    today = date.today()
    school_year = today.year if today.month >= 9 else today.year - 1

    # Started in 2025, now 2026/27 -> 2026 - 2025 + 1 = 2
    return school_year - start_year + 1 

def get_class_id(base_url, class_name):
    response = requests.get(base_url, timeout = 15)
    response.raise_for_status()

    # Find <option value="39">2.D</option> in the class list
    pattern = rf'<option[^>]*value="(\w+)"[^>]*>\s*{re.escape(class_name)}\s*</option>'
    match = re.search(pattern, response.text)

    if match is None:
        raise ValueError(f"Class {class_name} not found")

    return match.group(1)

def get_events(day, lessons, numbers):
    # Hours where a lesson really takes place
    taken = [int(lesson["hour"]) for lesson in lessons if not lesson["cancelled"]]
    events = []

    for absence in day["Absences"]:
        # Full name of the event is hiddent in the tooltip
        details = json.loads(absence["TooltipDetails"])
        name = details.get("removedinfo") or absence["Caption"]

        start = absence["Start"]
        end = start + absence["Duration"]

        for begin, caption in numbers.items():
            number = int(caption)

            # Lesson takes 45 minutes, the table shows lessons 1-8
            during_event = begin < end and begin + 45 > start
            if not during_event or number in taken or not 1 <= number <= 8:
                continue

            taken.append(number)
            last = events[-1] if events else None

            # Join neighbouring hours into one wide cell
            if last and last["name"] == name and last["first"] + last["span"] == number:
                last["span"] += 1
            else:
                events.append({"name": name, "first": number, "span": 1})

    return events

def get_week(base_url, class_id, groups):
    data = get_schedule(f"{base_url}/{get_term()}/Class/{class_id}")
    regular = get_schedule(f"{base_url}/Permanent/Class/{class_id}")
    numbers = get_hour_numbers(data)

    # Same format as in the data
    now = date.today()
    today = f"{now.day}.{now.month}."

    days = []

    for day, regular_day in zip(data["Days"], regular["Days"]):
        lessons = get_day_lessons(day, regular_day, groups, numbers)

        days.append({
            "name": day["DayAbbrev"],
            "date": day["Date"],
            "day_off": day["DayOffName"],
            "today": day["Date"] == today,
            "lessons": lessons,
            "events": get_events(day, lessons, numbers)
        })

    # Lesson numbers with their times, e.g. "8:00-8:45"
    hours = []
    for hour in data["Hours"]:
        hours.append({
            "number": int(hour["Caption"]),
            "time": f"{hour['BeginTime']}-{hour['EndTime']}",
        })

    return {"hours": hours, "days": days}
