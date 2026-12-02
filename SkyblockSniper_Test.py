# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
import requests
import time
import json
import os

WEBHOOK_URL = "WEBHOOK"
HYPIXEL_API_KEY = "API"

API_URL = "https://api.hypixel.net/v2/resources/skyblock/election"

INTERVAL = 300
STATE_FILE = "state.json"


def send_message(title, description):
    payload = {
        "username": "SkyBlock Notifier",
        "embeds": [
            {
                "title": title,
                "description": description,
                "color": 16766720
            }
        ]
    }

    response = requests.post(
        WEBHOOK_URL,
        json=payload,
        timeout=15
    )

    response.raise_for_status()


def check_skyblock():
    headers = {
        "API-Key": HYPIXEL_API_KEY
    }

    response = requests.get(
        API_URL,
        headers=headers,
        timeout=15
    )

    response.raise_for_status()

    data = response.json()

    if not data.get("success"):
        raise Exception("Failed to retrieve Hypixel data")

    mayor = data.get("mayor", {})

    roles = [mayor]

    if mayor.get("minister"):
        roles.append(mayor["minister"])

    if data.get("minister"):
        roles.append(data["minister"])

    names = []
    perks = []

    for role in roles:
        if isinstance(role, dict):
            if role.get("name"):
                names.append(role["name"].lower())

            for perk in role.get("perks", []):
                if isinstance(perk, dict):
                    perks.append(perk.get("name", "").lower())
                else:
                    perks.append(str(perk).lower())

    diana = (
        "diana" in names
        or "mythologicalritual" in perks
        or "mythological ritual" in perks
    )

    carnival = (
        "chivalrouscarnival" in perks
        or "chivalrous carnival" in perks
    )

    return {
        "diana": diana,
        "carnival": carnival
    }


def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as file:
            return json.load(file)

    return {
        "diana": False,
        "carnival": False
    }


def save_state(state):
    with open(STATE_FILE, "w") as file:
        json.dump(state, file)


def main():
    print("SkyBlock Notifier started!")

    previous_state = load_state()

    while True:
        try:
            events = check_skyblock()

            if events["diana"] and not previous_state["diana"]:
                send_message(
                    "👑 DIANA IS HERE!",
                    "Diana is currently active in Hypixel SkyBlock!\n"
                    "Get ready for the Mythological Ritual!"
                )

                print("Diana detected!")

            if events["carnival"] and not previous_state["carnival"]:
                send_message(
                    "🎪 CARNIVAL IS ACTIVE!",
                    "The Chivalrous Carnival perk is active!\n"
                    "It's time to visit the Carnival!"
                )

                print("Carnival detected!")

            previous_state = events
            save_state(previous_state)

            print("Check completed.")

        except Exception as error:
            print(f"Error: {error}")

        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()
