import json
import os

from boulder import Boulder

# Get the directory of the script
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# Build the path to the .json file
DATA_FILE = os.path.join(SCRIPT_DIR, "data/boulders.json")

class BoulderStore(object):
    def __init__(self):
        self.retrieve()
    
    def save(self):
        with open(DATA_FILE, "w") as f:
            json.dump([boulder.to_dict() for boulder in self.boulders], f, indent=4)
    
    def retrieve(self):
        try:
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
                self.boulders = [Boulder.from_dict(boulder_data) for boulder_data in data]
        except (FileNotFoundError, json.JSONDecodeError):
            self.boulders = []

    def add(self, boulder):
        self.boulders.append(boulder)
        self.save()

    def generate_id(self):
        if len(self.boulders) == 0:
            return 0
        return max(boulder.id for boulder in self.boulders) + 1
    
    def get_by_id(self, id):
        for boulder in self.boulders:
            if boulder.id == id:
                return boulder
        return None