 Wiremit Transfers Service

Customers send USD to saved recipients. The fee is 3% (minimum USD 2.00); amounts are USD 10 to 1,000.

Stack: Python 3.12, FastAPI, PostgreSQL 16, Docker, GitHub Actions.

 My focus
Backend: validation, exact money handling and tests. Rules that protect money are enforced
in both the API and the database.

 Start the service using docker desktop

1. Copy `.env.example` to `.env` and set a password.
2. Run `docker compose up --build`
3. Open in browser http://localhost:8000/docs to try the API.

Reset to fresh sample data: `docker compose down -v`

 Tests and queries
With the service running, in a second terminal:

    docker compose exec api pytest -v
    docker compose exec db psql -U wiremit -d wiremit -f /queries.sql


 API
| Method and path | Success | Errors |
|---|---|---|
| GET /health | 200 | 503 database unreachable |
| POST /transfers | 201 | 400 invalid input |
| GET /transfers/{id} | 200 | 404 |
| PATCH /transfers/{id}/cancel | 200 | 404, 409 not PENDING |
| GET /customers/{id}/transfers?status= | 200 | 400 bad status, 404 |

Example body: `{"customerId": 1, "recipientId": 1, "amount": 100}`

 Design decisions
- Money uses `Decimal` and `NUMERIC(10,2)`, never floating point.
- A composite foreign key stops a transfer using another customer's recipient.
- Cancel is a single conditional `UPDATE`, which avoids race conditions.

 Fee function: problems fixed
1. Rate was 0.3 (30%) instead of 0.03.
2. round(fee) rounded to whole dollars and lost the cents.
3. Floating point is inexact for money, so Decimal is used.

 Assumptions
- Amounts have at most 2 decimal places.
- Monthly totals include PENDING and PAID only
- Money is returned as strings to keep it exact.


