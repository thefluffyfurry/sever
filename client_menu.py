from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path


CONFIG_FILE = Path(__file__).with_name("client_config.json")
DEFAULT_SERVER_URL = "http://192.168.0.98:5000"


def load_server_url() -> str:
    if CONFIG_FILE.exists():
        try:
            data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            url = str(data.get("server_url", "")).strip()
            if url:
                return url.rstrip("/")
        except json.JSONDecodeError:
            pass
    return DEFAULT_SERVER_URL


def save_server_url(server_url: str) -> None:
    CONFIG_FILE.write_text(
        json.dumps({"server_url": server_url.rstrip("/")}, indent=2),
        encoding="utf-8",
    )


def request_json(server_url: str, path: str, method: str = "GET", payload: object | None = None) -> tuple[int, object]:
    data = None
    headers = {"Content-Type": "application/json"}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        server_url.rstrip("/") + path,
        data=data,
        headers=headers,
        method=method,
    )

    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        try:
            return exc.code, json.loads(exc.read().decode("utf-8"))
        except json.JSONDecodeError:
            return exc.code, {"error": exc.reason}
    except (urllib.error.URLError, TimeoutError) as exc:
        return 0, {"error": str(exc)}


def pause() -> None:
    input("\nPress Enter to continue...")


def print_json(value: object) -> None:
    print(json.dumps(value, indent=2))


def set_server_url(current_url: str) -> str:
    print(f"Current server URL: {current_url}")
    new_url = input("New server URL: ").strip()
    if not new_url:
        print("Kept current URL.")
        return current_url

    new_url = new_url.rstrip("/")
    save_server_url(new_url)
    print(f"Saved {new_url}")
    return new_url


def check_health(server_url: str) -> None:
    status, payload = request_json(server_url, "/health")
    print(f"HTTP status: {status}")
    print_json(payload)


def send_quick_message(server_url: str) -> None:
    message = input("Message to send: ").strip() or "hello"
    payload = {
        "app": "client_menu",
        "type": "quick_message",
        "message": message,
        "sent_at": datetime.now().isoformat(timespec="seconds"),
    }
    status, response = request_json(server_url, "/data", method="POST", payload=payload)
    print(f"HTTP status: {status}")
    print_json(response)


def send_name_value(server_url: str) -> None:
    name = input("Data name: ").strip() or "sample"
    value = input("Data value: ").strip() or "123"
    payload = {
        "app": "client_menu",
        "type": "name_value",
        "name": name,
        "value": value,
        "sent_at": datetime.now().isoformat(timespec="seconds"),
    }
    status, response = request_json(server_url, "/data", method="POST", payload=payload)
    print(f"HTTP status: {status}")
    print_json(response)


def send_json_text(server_url: str) -> None:
    print('Example: {"player":"Holly","score":10}')
    raw = input("JSON to send: ").strip()
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        print(f"Invalid JSON: {exc}")
        return

    status, response = request_json(server_url, "/data", method="POST", payload=payload)
    print(f"HTTP status: {status}")
    print_json(response)


def send_json_file(server_url: str) -> None:
    raw_path = input("Path to JSON file: ").strip().strip('"')
    path = Path(raw_path)
    if not path.exists():
        print("File does not exist.")
        return

    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Could not read JSON file: {exc}")
        return

    status, response = request_json(server_url, "/data", method="POST", payload=payload)
    print(f"HTTP status: {status}")
    print_json(response)


def run_test_app(server_url: str) -> None:
    raw_count = input("How many test messages? [5]: ").strip() or "5"
    try:
        count = max(1, min(int(raw_count), 100))
    except ValueError:
        count = 5

    for index in range(1, count + 1):
        payload = {
            "app": "test_app",
            "test_number": index,
            "message": f"automatic test message {index}",
            "sent_at": datetime.now().isoformat(timespec="seconds"),
        }
        status, response = request_json(server_url, "/data", method="POST", payload=payload)
        print(f"{index}/{count} HTTP {status}")
        if status == 0:
            print_json(response)
            return
        time.sleep(0.5)


def read_latest(server_url: str) -> None:
    raw_limit = input("How many latest messages? [10]: ").strip() or "10"
    status, payload = request_json(server_url, f"/latest?limit={raw_limit}")
    print(f"HTTP status: {status}")
    print_json(payload)


def show_template_help() -> None:
    print("Edit send_template.py when you want your own app data.")
    print("Change the build_payload() function, then run:")
    print("python send_template.py")


def print_menu(server_url: str) -> None:
    print("\nOther Computer Sender Menu")
    print("=" * 32)
    print(f"Server: {server_url}")
    print("1. Set server address")
    print("2. Check server health")
    print("3. Send quick message")
    print("4. Send name/value data")
    print("5. Send raw JSON text")
    print("6. Send JSON file")
    print("7. Run test app")
    print("8. Read latest server messages")
    print("9. How to use the template app")
    print("0. Exit")


def main() -> None:
    server_url = load_server_url()

    while True:
        print_menu(server_url)
        choice = input("Choose: ").strip()

        if choice == "0":
            return
        if choice == "1":
            server_url = set_server_url(server_url)
        elif choice == "2":
            check_health(server_url)
        elif choice == "3":
            send_quick_message(server_url)
        elif choice == "4":
            send_name_value(server_url)
        elif choice == "5":
            send_json_text(server_url)
        elif choice == "6":
            send_json_file(server_url)
        elif choice == "7":
            run_test_app(server_url)
        elif choice == "8":
            read_latest(server_url)
        elif choice == "9":
            show_template_help()
        else:
            print("Unknown menu option.")

        pause()


if __name__ == "__main__":
    main()
