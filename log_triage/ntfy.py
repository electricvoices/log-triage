import os

import requests


def format_alert(new: list[tuple[str, str]]) -> str:
    alerts: list[str] = [f"New log errors: {len(new)}"]
    for container, example in new:
        alerts.append(f"{container}: {example}")
    return "\n".join(alerts)


def send_alert(message: str) -> None:
    response = requests.post(
        url=f"{os.getenv('NTFY_URL')}Log-Triage",
        data=message,
        headers={"Authorization": f"Bearer {os.getenv('NTFY_API_KEY')}", "Title": "New Errors Found"},
        timeout=10)
    response.raise_for_status()

