# main.py

import os
import asyncpg
from typing import List
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from agents import Runner
from agent import Todo_Agent, TODO

load_dotenv()

app = FastAPI()

# ✅ CORS (dev safe)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATABASE_URL = os.getenv("DATABASE_URL")

# ------------------ Schemas ------------------

class ChatRequest(BaseModel):
    prompt: str

class TodoResponse(BaseModel):
    id: str
    title: str
    completed: bool

class ChatResponse(BaseModel):
    message: str
    todos: List[TodoResponse]

# ------------------ Startup ------------------

@app.on_event("startup")
async def startup():
    app.state.pool = await asyncpg.create_pool(DATABASE_URL)

@app.on_event("shutdown")
async def shutdown():
    await app.state.pool.close()

# ------------------ Chat Endpoint ------------------

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):

    if not request.prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt cannot be empty")

    # 🔥 RUN LLM AGENT
    try:
        result = await Runner.run(Todo_Agent, request.prompt)
        agent_result: TODO = result.final_output
        print("Agent Output:", agent_result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent failed: {str(e)}")

    message = ""

    async with app.state.pool.acquire() as conn:

        # ---------------- DELETE ----------------
        if agent_result.delete_todo_name:

            existing = await conn.fetchrow(
                "SELECT id FROM todos WHERE title = $1",
                agent_result.delete_todo_name
            )

            if existing:
                await conn.execute(
                    "DELETE FROM todos WHERE title = $1",
                    agent_result.delete_todo_name
                )
                message = f"Todo '{agent_result.delete_todo_name}' deleted."
            else:
                message = f"Todo '{agent_result.delete_todo_name}' not found."

        # ---------------- CREATE ----------------
        elif agent_result.todo_name:

            await conn.execute(
                "INSERT INTO todos (title, completed) VALUES ($1, false)",
                agent_result.todo_name
            )

            message = f"Todo '{agent_result.todo_name}' created."

        else:
            message = "No action detected."

        # ---------------- FETCH UPDATED TODOS ----------------
        rows = await conn.fetch(
            "SELECT id, title, completed FROM todos ORDER BY created_at DESC"
        )

        todos = [
            TodoResponse(
                id=str(row["id"]),
                title=row["title"],
                completed=row["completed"],
            )
            for row in rows
        ]

    return ChatResponse(message=message, todos=todos)


# ------------------ Run ------------------

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
