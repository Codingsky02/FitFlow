
import httpx
from getpass import getpass

BASE_URL = "http://127.0.0.1:8000/api/v1"

username = input("Admin username: ").strip()
password = getpass("Admin password: ")

with httpx.Client(timeout=20) as client:
    response = client.post(
        f"{BASE_URL}/auth/login",
        json={
            "identifier": username,
            "password": password,
        },
    )
    response.raise_for_status()

    headers = {
        "Authorization": f"Bearer {response.json()['access_token']}"
    }

    response = client.get(
        f"{BASE_URL}/trainers/",
        headers=headers,
    )
    response.raise_for_status()

    trainers = response.json()

    for trainer in trainers:
        print(
            "ID:", trainer.get("id"),
            "| Name:", trainer.get("name"),
            "| Active:", trainer.get("is_active"),
        )
