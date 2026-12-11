import json

from app.store import APPLICATIONS, RESUME, VACANCIES, short_salary

# Tool descriptions for the model. The model does not see our Python code:
# the request only carries this list. Each tool has:
# name - what the model uses to ask for a tool call
# description - when to call it: the model picks a tool based on this very text
# input_schema - which parameters can be passed, their types, and which are required

TOOLS = [
    # --- Vacancies ---
    {
        "name": "filter_vacancies",
        "description": (
            "Filter vacancies in the database by exact criteria: "
            "minimum salary, currency, work format, a word in the text."
        ),
        # nothing is required: the model passes only the filters it needs
        "input_schema": {
            "type": "object",
            "properties": {
                "min_salary": {
                    "type": "integer",
                    "description": "Lower salary bound, in the currency given by the currency parameter",
                },
                "currency": {
                    "type": "string",
                    "enum": ["RUB", "USD", "EUR"],
                },
                "work_format": {
                    "type": "string",
                    "enum": ["remote", "hybrid", "office"],
                },
                "keyword": {
                    "type": "string",
                    "description": "A word that must appear in the title or text, for example Go or RAG",
                },
            },
        },
    },
    {
        "name": "get_vacancy",
        "description": "Return the full text of a vacancy by id.",
        "input_schema": {
            "type": "object",
            "properties": {
                "vacancy_id": {"type": "integer"},
            },
            "required": ["vacancy_id"],
        },
    },

    # --- Resume ---
    {
        "name": "get_resume",
        "description": (
            "Return the user's resume. Call it when you need to compare a vacancy "
            "with the user's experience or write a cover letter."
        ),
        # no parameters, so properties is empty
        "input_schema": {
            "type": "object",
            "properties": {},
        },
    },

    # --- Application tracker ---
    {
        "name": "add_application",
        "description": (
            "Add an application to the application tracker. Call it only when the user "
            "has asked to apply or to add a vacancy to the tracker."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "company": {"type": "string"},
                "position": {"type": "string"},
                "vacancy_id": {
                    "type": "integer",
                    "description": "id of the vacancy in the database, if it is there",
                },
                "note": {
                    "type": "string",
                    "description": "A short note: why it is a good fit, what to pay attention to",
                },
            },
            "required": ["company", "position"],
        },
    },
    {
        "name": "list_applications",
        "description": "Show all of the user's applications in the tracker.",
        "input_schema": {
            "type": "object",
            "properties": {},
        },
    },
]


def filter_vacancies(min_salary=None, currency=None, work_format=None, keyword=None):
    result = []
    for v in VACANCIES:
        if min_salary is not None and v["salary_to"] < min_salary:
            continue
        if currency and v["currency"] != currency:
            continue
        if work_format and v["format"] != work_format:
            continue
        if keyword and keyword.lower() not in (v["title"] + v["text"]).lower():
            continue
        result.append({"id": v["id"], "title": v["title"], "company": v["company"],
                       "format": v["format"], "salary": short_salary(v)})
    return result


FUNCTIONS = {
    "filter_vacancies": filter_vacancies,
}


def run_tool(name: str, args: dict) -> str:
    result = FUNCTIONS[name](**args)
    return result if isinstance(result, str) else json.dumps(result, ensure_ascii=False)