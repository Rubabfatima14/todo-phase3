# agent.py

from agents import Agent, Runner, OpenAIChatCompletionsModel, set_tracing_disabled
from openai import AsyncOpenAI
from pydantic import BaseModel
from typing import Optional

# ------------------ Structured Output ------------------

class TODO(BaseModel):
    todo_name: Optional[str] = None
    todo_description: Optional[str] = None
    delete_todo_name: Optional[str] = None


# ------------------ Gemini Client ------------------

client = AsyncOpenAI(
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    api_key="AIzaSyDXbsig0bdcvYrnsnk87-0MIeagX1KOWZE"   # 🔴 move to .env in production
)

set_tracing_disabled(disabled=True)


# ------------------ Agent ------------------

Todo_Agent = Agent(
    name="Todo Agent",
    instructions="""
You are a Todo Agent.

If the user wants to CREATE a todo:
- Fill todo_name
- Fill todo_description
- Set delete_todo_name to null

If the user wants to DELETE a todo:
- Fill delete_todo_name
- Set todo_name and todo_description to null

If action is unclear, return all fields null.

Return structured JSON only.
""",
    output_type=TODO,
    model=OpenAIChatCompletionsModel(
        model="gemini-2.5-flash",
        openai_client=client
    ),
)
