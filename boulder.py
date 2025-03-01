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
        self.created_ts = datetime.datetime.now()