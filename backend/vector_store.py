import json
import os
import hashlib
from rapidfuzz import fuzz

DB_FILE = "db.json"

# Load DB
if os.path.exists(DB_FILE):
    with open(DB_FILE, "r") as f:
        DB = json.load(f)
else:
    DB = {}


def similarity(a, b):
    return fuzz.ratio(a, b) / 100  # normalize to 0-1


def find_similar(problem):

    best_score = 0
    best_match = None

    for stored_problem, data in DB.items():
        score = similarity(problem, stored_problem)

        if score > best_score:
            best_score = score
            best_match = data

    if best_match and best_score > 0.8:
        return {
            "meta": best_match,
            "score": best_score
        }

    return None


def store(problem, plan, tests, code, explanation):

    uid = hashlib.md5(problem.encode()).hexdigest()

    DB[problem] = {
        "id": uid,
        "plan": plan,
        "tests": tests,
        "code": code,
        "explanation": explanation
    }

    # Save to file
    with open(DB_FILE, "w") as f:
        json.dump(DB, f, indent=2)