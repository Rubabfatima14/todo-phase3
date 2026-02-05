"use client";

import { useState, FormEvent } from "react";
import axios from "axios";

interface Todo {
  id: string;
  title: string;
  completed: boolean;
}

export default function Home() {
  const [prompt, setPrompt] = useState("");
  const [todos, setTodos] = useState<Todo[]>([]);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (!prompt.trim()) return;

    setLoading(true);
    setMessage("");

    try {
      const response = await axios.post(
        "https://opulent-space-train-4jwprvv6w4j5cj75r-8000.app.github.dev/chat",
        { prompt }
      );

      const data = response.data;
      setMessage(data.message);
      setTodos(data.todos);
      setPrompt("");
    } catch (error: any) {
      if (axios.isAxiosError(error) && error.response) {
        setMessage(error.response.data.detail || "Server error");
      } else {
        setMessage("Network error");
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-zinc-50 dark:bg-black">
      <main className="w-full max-w-lg p-5 bg-white dark:bg-zinc-900 rounded-xl shadow-lg">
        <h1 className="text-2xl font-bold text-center mb-4 dark:text-white">
          🤖 AI Todo Chatbot
        </h1>

        {message && (
          <div className="mb-4 p-2 text-center text-sm rounded bg-zinc-100 dark:bg-zinc-800 dark:text-zinc-300">
            {message}
          </div>
        )}

        <form onSubmit={handleSubmit} className="flex gap-2 mb-4">
          <input
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="e.g. create reading book todo"
            disabled={loading}
            className="flex-1 p-2 rounded border bg-zinc-50 dark:bg-zinc-800 dark:text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          <button
            type="submit"
            disabled={loading}
            className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:bg-blue-400"
          >
            {loading ? "Thinking..." : "Send"}
          </button>
        </form>

        <div className="space-y-2">
          {todos.map((todo) => (
            <div
              key={todo.id}
              className={`p-2 rounded flex justify-between ${
                todo.completed
                  ? "bg-green-100 dark:bg-green-900"
                  : "bg-zinc-100 dark:bg-zinc-800"
              }`}
            >
              <span
                className={`dark:text-white ${
                  todo.completed ? "line-through opacity-70" : ""
                }`}
              >
                {todo.title}
              </span>
              <span>{todo.completed ? "✅" : ""}</span>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
}
