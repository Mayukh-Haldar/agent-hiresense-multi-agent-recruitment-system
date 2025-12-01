import json
import os
from datetime import datetime


def save_shortlist_json(shortlist, output_dir="ats/shortlists"):
    os.makedirs(output_dir, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(output_dir, f"shortlist_{ts}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(shortlist, f, indent=4)
    return path
