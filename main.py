from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal

import psycopg
from fastapi import FastAPI, HTTPException, Path, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.db import connect
from app.fees import calculate_fee

app = FastAPI(title="Wiremit Transfers")

MAX_ID = 2_147_483_647  # largest PostgreSQL INTEGER
Id = Annotated[int, Path(ge=1, le=MAX_ID)]
Status = Literal["PENDING", "PAID", "FAILED", "CANCELLED"]

# Column names are fixed text, never user input
COLUMNS = ('id, customer_id AS "customerId", recipient_id AS "recipientId", '
           'amount, fee, total, status, created_at AS "createdAt"')


class TransferIn(BaseModel):
    customerId: int = Field(strict=True, ge=1, le=MAX_ID)
    recipientId: int = Field(strict=True, ge=1, le=MAX_ID)
    amount: Decimal = Field(ge=10, le=1000, decimal_places=2)


class TransferOut(BaseModel):
    id: int
    customerId: int
    recipientId: int
    amount: Decimal  # sent as a string such as "100.00" to keep cents exact
    fee: Decimal
    total: Decimal
    status: Status
    createdAt: datetime


@app.exception_handler(RequestValidationError)
def invalid_input(request: Request, error: RequestValidationError):
    # FastAPI returns 422 by default; the brief asks for 400
    message = "; ".join(
        f"{'.'.join(str(p) for p in e['loc'])}: {e['msg']}" for e in error.errors())
    return JSONResponse(status_code=400, content={"detail": message})


@app.get("/health")
def health():
    try:
        with connect() as conn:
            conn.execute("SELECT 1")
    except psycopg.Error:
        return JSONResponse(status_code=503,
                            content={"status": "error", "detail": "database unreachable"})
    return {"status": "ok"}


@app.post("/transfers", status_code=201, response_model=TransferOut)
def create_transfer(body: TransferIn):
    with connect() as conn:
        if not conn.execute("SELECT 1 FROM customers WHERE id = %s",
                            (body.customerId,)).fetchone():
            raise HTTPException(400, "Customer does not exist")
        if not conn.execute("SELECT 1 FROM recipients WHERE id = %s AND customer_id = %s",
                            (body.recipientId, body.customerId)).fetchone():
            raise HTTPException(400, "Recipient does not belong to this customer")
        fee = calculate_fee(body.amount)
        return conn.execute(
            f"INSERT INTO transfers (customer_id, recipient_id, amount, fee, total) "
            f"VALUES (%s, %s, %s, %s, %s) RETURNING {COLUMNS}",
            (body.customerId, body.recipientId, body.amount, fee, body.amount + fee),
        ).fetchone()


@app.get("/transfers/{transfer_id}", response_model=TransferOut)
def get_transfer(transfer_id: Id):
    with connect() as conn:
        row = conn.execute(f"SELECT {COLUMNS} FROM transfers WHERE id = %s",
                           (transfer_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Transfer not found")
    return row


@app.patch("/transfers/{transfer_id}/cancel", response_model=TransferOut)
def cancel_transfer(transfer_id: Id):
    with connect() as conn:
        # Check and change in one statement, so two requests cannot both succeed
        row = conn.execute(
            f"UPDATE transfers SET status = 'CANCELLED' "
            f"WHERE id = %s AND status = 'PENDING' RETURNING {COLUMNS}",
            (transfer_id,)).fetchone()
        if row:
            return row
        if conn.execute("SELECT 1 FROM transfers WHERE id = %s", (transfer_id,)).fetchone():
            raise HTTPException(409, "Only PENDING transfers can be cancelled")
        raise HTTPException(404, "Transfer not found")


@app.get("/customers/{customer_id}/transfers", response_model=list[TransferOut])
def list_transfers(customer_id: Id, status: Status | None = None):
    with connect() as conn:
        if not conn.execute("SELECT 1 FROM customers WHERE id = %s",
                            (customer_id,)).fetchone():
            raise HTTPException(404, "Customer not found")
        return conn.execute(
            f"SELECT {COLUMNS} FROM transfers WHERE customer_id = %s "
            f"AND (%s::text IS NULL OR status = %s) ORDER BY created_at DESC, id DESC",
            (customer_id, status, status)).fetchall()
