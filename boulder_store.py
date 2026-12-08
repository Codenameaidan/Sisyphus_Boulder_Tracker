import json
import os

from boulder import Boulder

# Get the directory of the script
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# Data file location: set SBT_DATA_FILE to override, otherwise data/boulders.json next to this script.
# A relative SBT_DATA_FILE is resolved against the script directory, not the current working directory.
DATA_FILE = os.path.join(
    SCRIPT_DIR,
    os.path.expanduser(os.environ.get("SBT_DATA_FILE") or "data/boulders.json"),
)

class BoulderStoreLoadError(Exception):
    """Raised when the data file exists but can't be parsed. The file is left untouched."""
    pass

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
        except FileNotFoundError:
            # First run: no data yet, start empty. The file is created on first save.
            self.boulders = []
        except json.JSONDecodeError as e:
            # Don't fall back to an empty list here: the next save would overwrite the user's data.
            raise BoulderStoreLoadError(f"Could not parse {DATA_FILE}: {e}") from e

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