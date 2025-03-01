import datetime;

class Boulder(object):
    def __init__(self, id, name, description, interval, last_completed, completion_history):
        self.id = id
        self.name = name
        self.description = description
        self.interval = interval
        self.last_completed = last_completed
        if(last_completed == None):
            last_completed = datetime.datetime.now().strftime("%Y/%m/%d")
        self.completion_history = completion_history

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "interval": self.interval,
            "last_completed": self.last_completed,
            "completion_history": self.completion_history
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data["id"], data["name"], data["description"], data["interval"], data["last_completed"], data["completion_history"])