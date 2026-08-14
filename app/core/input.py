class InputHandler:

    def __init__(self):
        self._history = []

    def process(self, text: str) -> str:
        text = text.strip()
        self._history.append(text)
        return text

    def get_history(self) -> list[str]:
        return self._history

    def clear_history(self):
        self._history.clear()
