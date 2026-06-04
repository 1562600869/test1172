import json
import os
from pathlib import Path


def get_data_path():
    home = Path.home()
    return home / ".fleet_mgr.json"


def load_data():
    data_path = get_data_path()
    if not data_path.exists():
        return {
            "cars": {},
            "trips": [],
            "fuel_records": [],
            "maintain_records": []
        }
    with open(data_path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data):
    data_path = get_data_path()
    with open(data_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_car(plate):
    data = load_data()
    return data["cars"].get(plate)


def car_exists(plate):
    data = load_data()
    return plate in data["cars"]
