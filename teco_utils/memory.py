import sys
import os
import json

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from teco_utils.teco_server import wakeup_teco, sleep_teco, check_teco

CACHE_MEMORY_PATH = os.getenv("CACHE_MEMORY_PATH", "cache.json")
DIR = os.getenv("DIR", "")

def save_cache_memory(data):
    with open(CACHE_MEMORY_PATH, "w") as f:
        json.dump(data, f)

def get_cache_memory():
    if os.path.exists(CACHE_MEMORY_PATH):
        with open(CACHE_MEMORY_PATH, "r") as f:
            return json.load(f)
    else:
        print("I don't have memory cache")
        return []

def new_memory_direction(dir: str, name: str):
    if not dir: dir = input("Memory's name")
    if not name: name = input("Memory's name")
    new_memo_dir = os.path.abspath(dir)
    new_memo = {
        "direction": new_memo_dir,
        "name": name
    }
    actual_cache = get_cache_memory()
    if not new_memo in actual_cache:
        actual_cache.append(new_memo)
    else:
        print("La memoria ya existe")
        return
    save_cache_memory(actual_cache)
    
    r = input("Do you want reset teco? (y/n)").lower()
    while (r != "n" and r != "y"):
        r = input("Do you want reset teco? (y/n)").lower()
    if r == "y":
        set_memory(new_memo_dir)
        
def set_memory(dir:str):
    response = check_teco()
    if response: sleep_teco() 
    env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".env"))
    new_line = f'DIR = "{dir}"\n'
    lines = []
    with open(env_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    with open(env_path, "w", encoding="utf-8") as f:
        for line in lines:
            if line.strip().startswith("DIR"):
                f.write(new_line)
            else:
                f.write(line)
    if response: wakeup_teco()

def where_memory():
    return DIR