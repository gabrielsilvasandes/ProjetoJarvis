from app.ai.groq_client import GroqClient

class Jarvis:

    def __init__(self):
        self.ai = GroqClient()

    def process(self, text: str) -> str:
        return self.ai.ask(text)
