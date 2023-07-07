

class IDGenerator:
    def __init__(self):
        self.nextID = 1

    def next(self):
        id = self.nextID
        self.nextID += 1
        return id