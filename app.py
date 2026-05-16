from __future__ import annotations

import json
import urllib.error
import urllib.request
from datetime import datetime
import argparse
import client_menu
import time


SERVER_URL = "http://192.168.0.98:5000"
money = 0


def build_payload() -> dict:
    return {
        "app": "app.py",
        "message": f"{money}",
        "sent_at": datetime.now().isoformat(timespec="seconds"),
    }


def send_payload(server_url: str, payload: dict) -> None:
    request = urllib.request.Request(
        server_url.rstrip("/") + "/data",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            pass
            #print(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        print(f"Could not reach server: {exc}")




def _find_message_list(payload: object) -> list[object] | None:
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        if "id" in payload:
            return [payload]
        for key in ("messages", "items", "data", "results", "latest"):
            value = payload.get(key)
            if isinstance(value, list):
                return value
    return None


def _message_id(item: object) -> int:
    if not isinstance(item, dict):
        return -1
    value = item.get("id", -1)
    try:
        return int(value)
    except (TypeError, ValueError):
        return -1


def _extract_message(item: object) -> str:
    if not isinstance(item, dict):
        return ""

    message = item.get("message")
    if message is not None:
        return str(message)

    data = item.get("data")
    if isinstance(data, dict):
        nested_message = data.get("message")
        if nested_message is not None:
            return str(nested_message)

    return ""


def read_newest_message(server_url: str) -> str:
    status, payload = client_menu.request_json(server_url.rstrip("/"), "/latest?limit=100")
    if status == 0:
        if isinstance(payload, dict):
            return str(payload.get("error", ""))
        return ""

    messages = _find_message_list(payload)
    if not messages:
        return _extract_message(payload)

    newest = max(messages, key=_message_id)
    return _extract_message(newest)


def main() -> None:
    parser = argparse.ArgumentParser(description="Read only the newest message from the server.")
    parser.add_argument("--url", default=client_menu.load_server_url(), help="Server URL")
    args = parser.parse_args()

    print(f"\n{read_newest_message(args.url)}")
    #input("\nPress enter to exit...")

def main2():
    global money
    money = 0
    while True:
        input("\nadd money")
        money += 1
        send_payload(SERVER_URL, build_payload())
        main()


if __name__ == "__main__":
    #snedmessagedata = input("put your message here: ")
    #send_payload(SERVER_URL, build_payload())
    main2()
