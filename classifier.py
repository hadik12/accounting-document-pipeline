from typing import Literal

from pydantic import BaseModel, Field

import gemini

DocType = Literal["invoice", "receipt", "delivery_note", "other"]

SYSTEM = """\
You classify a scanned business document into exactly one type:
- invoice: a bill requesting payment; has an invoice number, line items with
  prices, and a total amount due.
- receipt: proof of a completed purchase (store/POS receipt); has prices and a
  paid total, usually no formal "invoice number".
- delivery_note: a packing slip / delivery note listing goods and QUANTITIES
  delivered, typically WITHOUT prices or a monetary total.
- other: anything that is none of the above.

Decide from the document's structure and labels, not just keywords."""


class Classification(BaseModel):
    doc_type: DocType = Field(description="one of invoice/receipt/delivery_note/other")
    reason: str = Field(description="brief evidence for the classification")


def classify(client, parts) -> Classification:
    return gemini.generate_structured(
        client, parts, "Classify this document.", SYSTEM, Classification
    )
