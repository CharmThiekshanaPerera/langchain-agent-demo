"""
ADVANCED LOCAL AI AGENT (NO API KEYS)
- Model: Ollama (phi)
- Tools: Weather, Math, Memory
- Uses safe orchestration (NO ReAct parser errors)
"""

from langchain_community.llms import Ollama
from langchain_core.tools import tool
from typing import List, Dict

# -----------------------
# TOOLS
# -----------------------

@tool
def get_weather(city: str) -> str:
    """Get weather for a given city."""
    return f"The weather in {city} is sunny with mild temperatures."


@tool
def add_numbers(a: int, b: int) -> int:
    """Add two integers."""
    return a + b


# -----------------------
# MEMORY (simple & stable)
# -----------------------

class ConversationMemory:
    def __init__(self):
        self.history: List[Dict[str, str]] = []

    def add_user(self, message: str):
        self.history.append({"role": "user", "content": message})

    def add_ai(self, message: str):
        self.history.append({"role": "assistant", "content": message})

    def format(self) -> str:
        formatted = ""
        for msg in self.history:
            formatted += f"{msg['role'].upper()}: {msg['content']}\n"
        return formatted.strip()


# -----------------------
# AGENT CORE
# -----------------------

class LocalAgent:
    def __init__(self):
        self.llm = Ollama(model="phi")
        self.memory = ConversationMemory()

    def extract_city(self, question: str) -> str:
        prompt = f"""
Extract ONLY the city name from the question below.
If no city is found, respond with 'UNKNOWN'.

Question: {question}
City:
"""
        return self.llm.invoke(prompt).strip()

    def decide_tool(self, question: str) -> str:
        prompt = f"""
You are an intent classifier.

Decide ONE tool:
- weather
- math
- chat

Question: {question}
Answer with only one word.
"""
        return self.llm.invoke(prompt).strip().lower()

    def respond(self, question: str) -> str:
        self.memory.add_user(question)

        intent = self.decide_tool(question)

        # -------- WEATHER --------
        if intent == "weather":
            city = self.extract_city(question)
            if city == "UNKNOWN":
                response = "Please tell me which city you want the weather for."
            else:
                weather = get_weather.invoke({"city": city})
                response = f"{weather}"

        # -------- MATH --------
        elif intent == "math":
            prompt = f"""
Extract TWO integers from the question.

Question: {question}
Format: a,b
"""
            numbers = self.llm.invoke(prompt).strip()
            try:
                a, b = map(int, numbers.split(","))
                result = add_numbers.invoke({"a": a, "b": b})
                response = f"The result is {result}."
            except Exception:
                response = "I couldn't extract numbers correctly."

        # -------- CHAT --------
        else:
            prompt = f"""
You are a helpful assistant.

Conversation so far:
{self.memory.format()}

User: {question}
Assistant:
"""
            response = self.llm.invoke(prompt)

        self.memory.add_ai(response)
        return response


# -----------------------
# MAIN LOOP
# -----------------------

def main():
    agent = LocalAgent()

    print("\n✅ Local AI Agent is running (type 'exit' to stop)\n")

    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit"]:
            print("👋 Goodbye!")
            break

        answer = agent.respond(user_input)
        print(f"\nAgent: {answer}\n")


if __name__ == "__main__":
    main()
