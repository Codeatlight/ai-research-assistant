from typing import Dict, Any
import json
import os

DB_FILE = os.path.join(os.path.dirname(__file__), "papers_db.json")

def load_db():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

import threading

_db_lock = threading.Lock()

def save_db(db):
    db_copy = db.copy()
    def _save():
        with _db_lock:
            with open(DB_FILE, "w") as f:
                json.dump(db_copy, f)
    threading.Thread(target=_save).start()

class PaperDB(dict):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.update(load_db())

    def __setitem__(self, key, value):
        super().__setitem__(key, value)
        save_db(self)
        
    def __delitem__(self, key):
        super().__delitem__(key)
        save_db(self)

papers_db: Dict[str, Dict[str, Any]] = PaperDB()
