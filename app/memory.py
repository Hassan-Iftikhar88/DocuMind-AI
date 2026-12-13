import re

FOLLOW_UP = r"\b(it|its|they|them|their|that|this|those|these|he|she)\b|^(and|what about|how about)\b"

class Memory:
    def __init__(self):
        self.history = []
        self.topic = ""

    def make_question(self, question):
        """Add the earlier topic if this looks like a follow-up."""
        if self.topic and re.search(FOLLOW_UP, question.lower()):
            return f"{question} (Earlier question, for context: {self.topic})"
        self.topic = question
        return question

    def add(self, question, result):
        self.history.append({"question": question, "result": result})

    def clear(self):
        self.history, self.topic = [], ""

if __name__ == "__main__":
    memory = Memory()
    print(memory.make_question("What is the similarity index limit for plagiarism?"))
    print(memory.make_question("What about a single source of it?"))