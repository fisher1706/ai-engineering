# Interview: Market-Online, Python Developer, AI Assistant Team

Two rounds: technical and meeting the team.

Technical:
- How to protect an assistant from prompt injection. I said: separate instructions from data, don't give the model tools with excessive permissions, validate tool arguments in code, require user confirmation before dangerous actions.
- How to reduce cost. Cache identical requests, use a small model for simple questions, trim the conversation history.
- asyncio: how a coroutine differs from a thread.
- Redis: how to implement a per-user rate limit.

System design task: a support assistant handling 10,000 conversations per hour. We discussed a queue, streaming, timeouts for the LLM API, and fallback to a human operator.

Outcome: offer of ₽230,000. Thinking it over.
