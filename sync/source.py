import json
import re
from datetime import date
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
    for atom in get_my_lessons(regular_day, groups):
        lesson = simplify(atom, numbers)
        if lesson["hour"] not in taken_hours:
            lesson["cancelled"] = True
            lessons.append(lesson)

    # Sort by lesson number
    lessons.sort(key=lambda lesson: int(lesson["hour"]))
    return lessons

def get_week(base_url, class_id, groups):
    data = get_schedule(f"{base_url}/Actual/Class/{class_id}")
    regular = get_schedule(f"{base_url}/Permanent/Class/{class_id}")
    numbers = get_hour_numbers(data)

    days = []
    for day, regular_day in zip(data["Days"], regular["Days"]):
        days.append({
            "name": day["DayAbbrev"],
            "date": day["Date"],
            "day_off": day["DayOffName"],
            "lessons": get_day_lessons(day, regular_day, groups, numbers), 
        })
        
    return days

# Runs only when this file is executed directly 
if __name__ == "__main__":
    base_url = "https://bakalari.spssol.cz/bakaweb/Timetable/Public"
    data = get_schedule(f"{base_url}/Actual/Class/39")
    regular = get_schedule(f"{base_url}/Permanent/Class/39")
    
    groups = ["1"]
    numbers = get_hour_numbers(data)

    for day, regular_day in zip(data["Days"], regular["Days"]):
        print(day["DayAbbrev"], day["Date"], day["DayOffName"])
        for lesson in get_day_lessons(day, regular_day, groups, numbers):
            print(" ", lesson)
