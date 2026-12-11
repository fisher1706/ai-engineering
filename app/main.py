import json
import os

from anthropic import Anthropic, APIError
from anthropic.types import MessageParam
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from pathlib import Path


load_dotenv()


client = Anthropic(max_retries=3)

MODEL = os.environ["MODEL"]

SYSTEM = """
You are a career assistant for a developer. You help people find IT jobs:
research job postings, prepare for interviews, and write cover letters.
Always write in English, be brief and to the point.
"""


DATA = Path("data")
VACANCIES = json.loads((DATA / "vacancies.json").read_text(encoding="utf-8"))
RESUME = (DATA / "resume.md").read_text(encoding="utf-8")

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


@app.get("/api/vacancies")
def list_vacancies():
    return [
        {"id": v["id"],
         "title": v["title"],
         "company": v["company"],
         "city": v["city"],
         "format": v["format"],
         "salary": short_salary(v)} for v in VACANCIES
    ]

def short_salary(v: dict) -> str:
    sign = {"RUB": "₽", "USD": "$", "EUR": "€"}[v["currency"]]
    salary = f"{v["salary_from"]:,} - {v["salary_to"]:,} {sign}"
    return salary.replace(",", " ")


@app.get("/api/vacancies/{vacancy_id}")
def get_vacancy(vacancy_id: int):
    for v in VACANCIES:
        if v["id"] == vacancy_id:
            return v
    raise HTTPException(404, "Vacancy not found!")


@app.get("/api/resume")
def get_resume():
    return {"text": RESUME}


class Match(BaseModel):
    score: int
    strengths: list[str]
    gaps: list[str]


class VacancyAnalysis(BaseModel):
    title: str
    company: str
    salary_from: str | None
    salary_to: str | None
    currency: str | None
    format: str | None
    skills: list[str]
    match: Match


class AnalyzeRequest(BaseModel):
    text: str


@app.post("/api/vacancies/analyze")
def analyze_vacancy(req: AnalyzeRequest) -> VacancyAnalysis | None:
    messages: list[MessageParam] = [{
        "role": "user",
        "content": (
            "Analyze the job posting and compare it with the resume. "
            "Assign a score—please be honest in your assessment.\n\n"
            f"<vacancy>\n{req.text}\n</vacancy>\n\n"
            f"<resume>\n{RESUME}\n</resume>"
        ),
    }]
    response = client.messages.parse(
        model=MODEL,
        max_tokens=1500,
        messages=messages,
        output_format=VacancyAnalysis,
    )
    return response.parsed_output


app.mount("/", StaticFiles(directory="web", html=True), name="web")