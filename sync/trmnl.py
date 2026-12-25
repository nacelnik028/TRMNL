import requests


def send(webhook_url, data):
    # TRMNL expects the data inside "merge_variables"
    payload = {"merge_variables": data}

    response = requests.post(webhook_url, json=payload, timeout=15)
    response.raise_for_status()