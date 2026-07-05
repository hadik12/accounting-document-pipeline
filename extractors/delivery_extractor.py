from pydantic import BaseModel, Field

import gemini
from models import DeliveryLineItem

DOC_TYPE = "delivery_note"

SYSTEM = """\
Extract the fields of this DELIVERY NOTE / packing slip. It lists goods and the
QUANTITIES delivered and usually has NO prices. Capture the supplier, the note
number, the recipient, and each delivered line (name, quantity, unit). It may be
rotated or in any language. Use null for anything not printed."""


class DeliveryNoteData(BaseModel):
    supplier: str | None = Field(default=None, description="Sender / supplier name")
    delivery_note_number: str | None = None
    date: str | None = Field(default=None, description="Delivery date, ISO YYYY-MM-DD")
    recipient: str | None = Field(default=None, description="Who received the goods")
    line_items: list[DeliveryLineItem] = Field(default_factory=list)


def extract(client, parts) -> DeliveryNoteData:
    return gemini.generate_structured(
        client, parts, "Extract the delivery note data.", SYSTEM, DeliveryNoteData
    )


def summarize(data: DeliveryNoteData) -> dict:
    return {"counterparty": data.supplier, "number": data.delivery_note_number, "date": data.date,
            "currency": None, "total": None, "payment_method": None,
            "recipient": data.recipient, "line_item_count": len(data.line_items)}
