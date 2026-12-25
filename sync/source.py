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

# Runs only when this file is executed directly 
if __name__ == "__main__":
    data = get_schedule("https://bakalari.spssol.cz/bakaweb/Timetable/Public/Permanent/Class/39")
    print(data.keys())
    print([d["DayAbbrev"] for d in data["Days"]])


