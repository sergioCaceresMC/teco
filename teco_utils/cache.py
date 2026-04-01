import sys
import os
import json

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

CACHE = os.getenv("CACHE_PATH", "cache.json")
DIR = os.getenv("DIR", "")
CACHE_PATH = os.path.abspath(os.path.join(DIR, CACHE))

def get_cache():
    if os.path.exists(CACHE_PATH):
        with open(CACHE_PATH, "r") as f:
            return json.load(f)
    else:
        print("I don't have cache")
        return []

def save_cache(data):
    with open(CACHE_PATH, "w") as f:
        json.dump(data, f)