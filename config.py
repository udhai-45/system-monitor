import json
import os

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")


def load_config(path=CONFIG_FILE):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Config file not found: {path}")
        raise SystemExit(1)
    except json.JSONDecodeError as e:
        print(f"config.json is not valid JSON: {e}")
        raise SystemExit(1)