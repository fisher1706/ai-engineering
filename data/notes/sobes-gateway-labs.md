# Interview: Gateway Labs, Go Developer (AI Infrastructure)

Technical round, 1 hour 20 minutes.

Questions:
- How to proxy a streaming LLM response through a Go service: SSE, http.Flusher, cancellation via context if the client disconnects.
- How to track tokens and cost per team when the response is streamed. Usage arrives at the end of the stream; we write it to Kafka and aggregate.
- Retries to the provider: which errors to retry (429, 5xx), which not to (400), exponential backoff with jitter.
- Rate limiter: token bucket in Redis.

Live coding: a worker pool in Go that limits the number of concurrent requests to an LLM API.

Outcome: final round next week.
