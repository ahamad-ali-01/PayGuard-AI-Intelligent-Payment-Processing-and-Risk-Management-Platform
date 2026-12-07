# Architecture and decisions
```mermaid
flowchart LR
 Browser --> Nginx --> Spring[Spring Boot modular service]
 Spring --> Postgres[(PostgreSQL)]
 Spring --> FastAPI[Risk and policy retrieval]
 FastAPI --> Model[Logistic model]
 FastAPI -. optional .-> Bedrock
```
Payment, refund, transaction history, audit and users share a database and process to keep payment mutations atomic. AI is a separately deployed service; Nginx is the edge router. This is not nine independently deployed microservices. JDBC was selected instead of JPA for explicit row locks and SQL constraints. No Redis or asynchronous broker is wired. No payment provider integration exists.
```mermaid
stateDiagram-v2
 [*] --> INITIATED
 INITIATED --> AUTHORIZED
 INITIATED --> FAILED
 INITIATED --> CANCELLED
 AUTHORIZED --> CAPTURED
 AUTHORIZED --> FAILED
 AUTHORIZED --> CANCELLED
 CAPTURED --> PARTIALLY_REFUNDED
 CAPTURED --> REFUNDED
 PARTIALLY_REFUNDED --> PARTIALLY_REFUNDED
 PARTIALLY_REFUNDED --> REFUNDED
```
```mermaid
erDiagram
 ACCOUNTS ||--o{ PAYMENTS : owns
 PAYMENTS ||--o{ REFUNDS : receives
 ACCOUNTS ||--o{ AUDIT : generates
 PAYMENTS ||--o{ AUDIT : records
 ACCOUNTS ||--o{ TICKETS : opens
```
Payment creation uses a unique owner/idempotency key, conflicts check original amount/method/currency. Refund locks payment row before checking refund idempotency and balance. Risk failure leaves score null and does not block simulation. Scores are not calibrated fraud probabilities. UI uses memory-only bearer token and same-origin proxy.
