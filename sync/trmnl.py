import requests

def send(webhook_url, days):
    # TRMNL expect the data inside "merge_variables"
    payload = {"merge_variables": {"days": days}}

    response = requests.post(webhook_url, json = payload, timeout = 15)
    response.raise_for_status()
    