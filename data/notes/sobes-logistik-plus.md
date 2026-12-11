# Interview: Logistic Plus, AI Engineer (technical round)

Lasted 1.5 hours, two interviewers: the team lead and an AI engineer.

What they asked:
- How tool calling differs from asking the model to "return JSON with the function name". Answer: models are trained on the tool format, the API validates the tool name, and the arguments arrive in a separate block.
- How to keep an agent from getting stuck in a loop. I talked about a step limit and a timeout for the whole run.
- How to choose a chunk size for RAG. I said: it depends on the documents; start with 500–800 tokens with overlap, then measure on test questions.
- What to do if answers got worse after a prompt change. You need a set of test questions and a run before and after.

Live coding: write a function that calls an LLM and retries the request on a 429 error with exponential backoff.

Outcome: invited to the final round. Feedback: strong on RAG, weak on cost — I couldn't estimate how much 1,000 conversations would cost.
