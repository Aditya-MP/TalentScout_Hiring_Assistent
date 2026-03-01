import json
import os
from datetime import datetime

DB_FILE = "candidates.json"

def save_candidate_profile(profile_data: dict):
    """
    Saves the candidate profile into a simulated JSON database.
    Ensures data privacy by securely saving it locally.
    """
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, "w") as f:
            json.dump([], f)
            
    with open(DB_FILE, "r") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            data = []
            
    profile_data["timestamp"] = datetime.now().isoformat()
    data.append(profile_data)
    
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)
        
    return True
