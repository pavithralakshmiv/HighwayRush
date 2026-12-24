"""JSON saving. Missing or damaged values fall back to defaults."""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "save.json")
DEFAULT = {"coins": 0, "high_score": 0, "best_distance": 0.0, "scores": [],
           "owned": [0], "selected": 0, "upgrades": {}, "completed": [],
           "music": 0.4, "sfx": 0.6, "env": 0, "mode": "Endless"}


def load():
    data = json.loads(json.dumps(DEFAULT))  # fresh copy
    try:
        with open(PATH, encoding="utf-8") as f:
            stored = json.load(f)
        for key, value in data.items():
            new = stored.get(key)
            number = isinstance(value, (int, float)) and isinstance(new, (int, float))
            if number or type(new) is type(value):
                data[key] = new
    except (OSError, ValueError, AttributeError):
        pass
    data["owned"] = [i for i in data["owned"] if i in range(5)] or [0]
    if data["selected"] not in data["owned"]:
        data["selected"] = 0
    data["env"] = int(data["env"]) % 3
    return data


def save(data):
    try:
        os.makedirs(os.path.dirname(PATH), exist_ok=True)
        with open(PATH + ".tmp", "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        os.replace(PATH + ".tmp", PATH)
    except OSError as error:
        print("Could not save:", error)
