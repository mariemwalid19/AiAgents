from collections import defaultdict, deque
import threading

class Message:
    def __init__(self, sender: str, content: dict):
        self.sender = sender
        self.content = content
        self.timestamp = threading.get_native_id()  

class MessageBroker:
    def __init__(self):
        self.subscribers = {}
        self.history = deque(maxlen=500)

    def register(self, name: str, handler):
        self.subscribers[name] = handler

    def publish(self, message: Message):
        self.history.append(message)
        for name, handler in self.subscribers.items():
            if name != message.sender:
                handler(message)

    def get_message_history(self):
        return list(self.history)

    def get_registered_agents(self):
        return list(self.subscribers.keys())