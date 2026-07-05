from pydantic import BaseModel, Field

import gemini
from models import PricedLineItem

DOC_TYPE = "receipt"

SYSTEM = """\
Extract the fields of this store/POS RECEIPT. It may be a photo, rotated, or in
any language. Numbers must be plain (dot decimal). Use null for anything not
printed; never invent values."""


class ReceiptData(BaseModel):
    merchant: str | None = Field(default=None, description="Store / merchant name")
    date: str | None = Field(default=None, description="Purchase date, ISO YYYY-MM-DD")
    currency: str | None = Field(default=None, description="ISO code or symbol")
    line_items: list[PricedLineItem] = Field(default_factory=list)
    total: float | None = Field(default=None, description="Total paid")
    payment_method: str | None = Field(default=None, description="cash/card if printed")


def extract(client, parts) -> ReceiptData:
    return gemini.generate_structured(client, parts, "Extract the receipt data.", SYSTEM, ReceiptData)


def summarize(data: ReceiptData) -> dict:
    return {"counterparty": data.merchant, "number": None, "date": data.date,
            "currency": data.currency, "total": data.total, "payment_method": data.payment_method,
            "recipient": None, "line_item_count": len(data.line_items)}
