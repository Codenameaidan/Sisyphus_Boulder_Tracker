import pickle
import os

# Get the directory of the script
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# Build the path to the .pkl file
DATA_FILE = os.path.join(SCRIPT_DIR, "boulders.pkl")

class BoulderStore(object):
    def __init__(self):
        self.retrieve()
    
    def save(self):
        with open(DATA_FILE, "wb") as f:
            pickle.dump(self.boulders, f)
    
    def retrieve(self):
        try:
            with open(DATA_FILE, "rb") as f:
                self.boulders = pickle.load(f)
        except (EOFError, FileNotFoundError):
            self.boulders = []

    def add(self, boulder):
        self.boulders.append(boulder)
        self.save()

    def generate_id(self):
        if len(self.boulders) == 0:
            return 0
        return max([boulder.id for boulder in self.boulders]) + 1
    
    def get_by_id(self, id):
        for boulder in self.boulders:
            if boulder.id == id:
                return boulder
        return None