BEGIN;

Create Table Ticket (
  id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name TEXT NOT NULL,
  body TEXT NOT NULL,
  status TEXT DEFAULT 'CREATED' CHECK (status in ('CREATED', 'PROCESSING', 'DONE', 'FAILED')) NOT NULL,
  result JSONB,
  created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
  updated_at TIMESTAMPTZ DEFAULT now() NOT NULL
);

Create Table Outbox (
  id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  ticket_id BIGINT REFERENCES Ticket(id) NOT NULL,
  event_type TEXT NOT NULL,
  payload JSONB NOT NULL,
  created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
  sent_at TIMESTAMPTZ
);

Create index outbox_unsent_id on Outbox(id) where sent_at is NULL;

COMMIT;
