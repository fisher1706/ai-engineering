import json
import os

from anthropic import Anthropic, APIError
from anthropic.types import MessageParam
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel


load_dotenv()


client = Anthropic(max_retries=3)

MODEL = os.environ["MODEL"]

SYSTEM = """
You are a career assistant for a developer. You help people find IT jobs:
research job postings, prepare for interviews, and write cover letters.
Write in Russian, be brief and to the point.
"""

app = FastAPI()

class ChatRequest(BaseModel):
    messages: list[MessageParam]

def event(data: dict) -> str:
    return f"data: {json.dumps(data, ensure_ascii=False)}\n\n"

@app.post("/api/chat")
def chat(req: ChatRequest):
    def events():
        try:
            with client.messages.stream(
                model=MODEL,
                max_tokens=1024,
                system=SYSTEM,
                messages=req.messages,
            ) as stream:
                for text in stream.text_stream:
                    yield event({"type": "text", "text": text})
        except APIError as e:
            yield event({"type": "error", "message": e.message})
        yield event({"type": "done"})
    return StreamingResponse(events(), media_type="text/event-stream")


app.mount("/", StaticFiles(directory="web", html=True), name="web")