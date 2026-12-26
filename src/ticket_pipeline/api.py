import os
import psycopg

from fastapi import FastAPI, HTTPException
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from pydantic import BaseModel

DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://myuser:mysecretpassword@127.0.0.1:5432/ticket-online")

app = FastAPI()

class TicketIn(BaseModel):
    name: str
    body: str


@app.post("/tickets", status_code=202)
def create_ticket(ticket: TicketIn):
    # transaction. rolls back if atleast one insertion fails
    with psycopg.connect(DATABASE_URL,
        row_factory=dict_row) as conn:
        row = conn.execute(
            "INSERT INTO ticket (name, body) values (%s, %s) RETURNING id, status",
            (ticket.name, ticket.body),
        ).fetchone()

        conn.execute(
            "INSERT INTO outbox (ticket_id, event_type, payload) values (%s, %s, %s) RETURNING id, ticket_id, created_at",
            (row['id'], "ticket.created", Jsonb({ "ticket_id": row["id"], "body": ticket.body }))
        )

        return row

@app.get("/tickets/{ticket_id}", status_code=200)
def get_ticket(ticket_id: int):
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        ticket = conn.execute("SELECT * from ticket where id = %s", (ticket_id,)).fetchone()
        if not ticket:
            raise HTTPException(404, f"ticket with id {ticket_id} not found")
        return ticket
