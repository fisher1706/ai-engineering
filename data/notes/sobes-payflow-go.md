# Interview: PayFlow, Go Developer (Middle)

First technical round, 1 hour.

Questions:
- What happens if you read from a closed channel. Answer: you get the zero value and ok=false.
- How a mutex works and when RWMutex is better.
- What context is for and how to cancel a database query on timeout.
- Transaction isolation levels in PostgreSQL, what a phantom read is.
- How to make a payment idempotent: an idempotency key and a unique index.

Task: find a race condition in code with a map and goroutines, fix it with a mutex.

Outcome: rejected. Reason: I was shaky on transactions and indexes. Need to review: B-tree, composite indexes, EXPLAIN.
