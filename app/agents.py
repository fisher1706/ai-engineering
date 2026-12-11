import os

from anthropic import Anthropic
from anthropic.types import MessageParam, ToolResultBlockParam
from dotenv import load_dotenv

from app.tools import TOOLS, run_tool

load_dotenv()

client = Anthropic(max_retries=3)

MODEL = os.environ["MODEL"]

SYSTEM = """You are a career assistant for software developers. You help them find jobs in IT.
You can compare a vacancy with the user's resume, search for vacancies in the database,
write cover letters and add applications to the tracker.

Rules:
- Answer questions about the resume and vacancies only from tool data; do not make anything up.
- When you mention a vacancy from the database, include its id in the format #12.
- Add an application to the tracker only if the user explicitly asked for it.
- Write in English, briefly and to the point."""

MAX_STEPS = 8  # limit on model calls per request, so the agent cannot loop forever
MAX_TOKENS = 2048
PREVIEW_LENGTH = 300  # how much of a tool result is shown in the chat


def run_agent(messages: list[MessageParam]):
    """Agent loop: call the model, run the tools it asks for, repeat until it replies with text.

    Yields events for the chat: "text", "tool_call" and "tool_result".
    """
    messages = list(messages)  # copy, so the caller's history is not changed

    for _ in range(MAX_STEPS):
        # 1. Ask the model and stream its text to the chat
        with client.messages.stream(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            system=SYSTEM,
            tools=TOOLS,
            messages=messages,
        ) as stream:
            for text in stream.text_stream:
                yield {"type": "text", "text": text}
            response = stream.get_final_message()

        # 2. No tools requested: this was the final answer
        if response.stop_reason != "tool_use":
            return

        # 3. Run each requested tool
        tool_results: list[ToolResultBlockParam] = []
        for block in response.content:
            if block.type != "tool_use":
                continue

            yield {"type": "tool_call", "name": block.name, "input": block.input}
            output, is_error = call_tool(block.name, block.input)
            yield {"type": "tool_result", "name": block.name, "output": output[:PREVIEW_LENGTH]}

            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,  # links the result to the model's request
                "content": output,
                "is_error": is_error,
            })

        # 4. Add the request and all its results to the history for the next step
        messages.append({"role": "assistant", "content": response.content})
        messages.append({"role": "user", "content": tool_results})

        # Separate this step's text from the next one
        yield {"type": "text", "text": "\n\n"}

    yield {"type": "text", "text": "\n\nStopped: too many steps. Please refine the task."}


def call_tool(name: str, args: dict) -> tuple[str, bool]:
    """Run a tool and return (output, is_error). Errors go to the model instead of crashing the server."""
    try:
        return run_tool(name, args), False
    except Exception as e:
        return f"Error: {e}", True
