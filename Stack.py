class Stack():
    def __init__(self):
        self.stack = []

    def push(self, data):
        if data == "":
          self.pop()
        else:
            self.stack.append(data)

    def pop(self):
        if self.stack:
            return self.stack.pop()
        else:
            return None

    def peek(self):
        if self.stack:
            return self.stack[-1]
        else:
            return None