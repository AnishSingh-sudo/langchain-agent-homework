import os
import math
import requests
from datetime import datetime
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from langchain.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

load_dotenv()


@tool
def get_current_time(timezone: str = "America/Toronto") -> str:
    """Get the current time in a timezone."""
    try:
        now = datetime.now(ZoneInfo(timezone))
        return now.strftime("%Y-%m-%d %I:%M:%S %p %Z")
    except:
        return "Invalid timezone."


@tool
def calculate(expression: str) -> str:
    """Calculate a math expression."""
    try:
        result = eval(expression)
        return f"Result: {result}"
    except Exception as e:
        return f"Error: {e}"


@tool
def get_weather(location: str) -> str:
    """Get current weather for a city."""
    try:
        url = f"https://wttr.in/{location}?format=3"
        response = requests.get(url)

        if response.status_code == 200:
            return response.text
        else:
            return "Could not get weather."
    except Exception as e:
        return f"Weather error: {e}"


@tool
def word_count(text: str) -> str:
    """Count words in text."""
    count = len(text.split())
    return f"Word count: {count}"


tools = [get_current_time, calculate, get_weather, word_count]

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

system_prompt = """
You are a helpful personal research assistant.
Use tools whenever needed.
Keep answers simple and short.
"""

agent = create_react_agent(
    model=llm,
    tools=tools,
    prompt=system_prompt
)

chat_history = []

print("Personal Research Assistant")
print("Type exit to stop")

while True:
    user_input = input("\nYou: ")

    if user_input.lower() == "exit":
        break

    chat_history.append({"role": "user", "content": user_input})

    try:
        result = agent.invoke({"messages": chat_history})
        answer = result["messages"][-1].content
        print("\nAgent:", answer)

        chat_history.append({"role": "assistant", "content": answer})

    except Exception as e:
        print("\nError:", e)