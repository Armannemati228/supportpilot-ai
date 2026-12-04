from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4
import os

app = FastAPI(
    title="SupportPilot AI",
    description="AI Customer Support Assistant API",
    version="0.1.0",
)

origins = [
    item.strip()
    for item in os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
    if item.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)

BASE_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_FILE = BASE_DIR / "data" / "knowledge.md"
tickets: list[dict] = []


class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)
    customer_email: str | None = None


class ChatResponse(BaseModel):
    answer: str
    source: str
    needs_human: bool
    ticket_id: str | None = None


def find_answer(question: str) -> str | None:
    if not KNOWLEDGE_FILE.exists():
        return None
    knowledge = KNOWLEDGE_FILE.read_text(encoding="utf-8")
    question_words = set(question.lower().split())
    best_score = 0
    best_answer = None
    for paragraph in knowledge.split("\n\n"):
        words = set(paragraph.lower().split())
        score = len(question_words & words)
        if score > best_score:
            best_score = score
            best_answer = paragraph.strip()
    return best_answer if best_score >= 2 else None


@app.get("/")
def home():
    return {"name": "SupportPilot AI", "status": "running", "version": "0.1.0"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    answer = find_answer(request.question)
    if answer:
        return ChatResponse(
            answer=answer,
            source="knowledge_base",
            needs_human=False,
        )

    ticket = {
        "id": str(uuid4()),
        "question": request.question,
        "customer_email": request.customer_email,
        "status": "open",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    tickets.append(ticket)
    return ChatResponse(
        answer="I couldn't find a verified answer. Your request has been forwarded to our support team.",
        source="human_handoff",
        needs_human=True,
        ticket_id=ticket["id"],
    )


@app.get("/api/tickets")
def get_tickets():
    return {"tickets": tickets, "total": len(tickets)}


@app.get("/api/tickets/{ticket_id}")
def get_ticket(ticket_id: str):
    for ticket in tickets:
        if ticket["id"] == ticket_id:
            return ticket
    raise HTTPException(status_code=404, detail="Ticket not found")


@app.get("/api/stats")
def stats():
    return {
        "total_tickets": len(tickets),
        "open_tickets": sum(1 for ticket in tickets if ticket["status"] == "open"),
    }
