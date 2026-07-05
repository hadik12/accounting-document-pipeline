from pydantic import BaseModel, Field

import gemini
from models import PricedLineItem

DOC_TYPE = "invoice"

SYSTEM = """\
Extract the fields of this INVOICE. The document may be rotated or in any
language. Numbers must be plain (dot decimal, no thousands separators). Use null
for anything not printed; never invent values."""


class InvoiceData(BaseModel):
    vendor: str | None = Field(default=None, description="Supplier / seller name")
    invoice_number: str | None = None
    date: str | None = Field(default=None, description="Invoice date, ISO YYYY-MM-DD")
    currency: str | None = Field(default=None, description="ISO code (USD, EUR, ...) or symbol")
    line_items: list[PricedLineItem] = Field(default_factory=list)
    total: float | None = Field(default=None, description="Final amount due")


def extract(client, parts) -> InvoiceData:
    return gemini.generate_structured(client, parts, "Extract the invoice data.", SYSTEM, InvoiceData)


def summarize(data: InvoiceData) -> dict:
    return {"counterparty": data.vendor, "number": data.invoice_number, "date": data.date,
            "currency": data.currency, "total": data.total, "payment_method": None,
            "recipient": None, "line_item_count": len(data.line_items)}
