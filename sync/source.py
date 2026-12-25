import json 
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

# Runs only when this file is executed directly 
if __name__ == "__main__":
    data = get_schedule("https://bakalari.spssol.cz/bakaweb/Timetable/Public/Permanent/Class/39")
    
    groups = ["1"]
    for day in data["Days"]:
        lessons = get_my_lessons(day, groups)
        print(day["DayAbbrev"], [a["SubjectAbbrev"] for a in lessons])

