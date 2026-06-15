from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from uuid import uuid4

from agent import agent

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str
    thread_id: str | None = None


class ChatResponse(BaseModel):
    answer: str
    thread_id: str


@app.post("/chat", response_model=ChatResponse)
def chat(data: ChatRequest):
    thread_id = data.thread_id or str(uuid4())

    response = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": data.message,
                }
            ]
        },
        config={
            "configurable": {
                "thread_id": thread_id
            }
        }
    )

    answer = response["messages"][-1].content

    return {
        "answer": answer,
        "thread_id": thread_id,
    }