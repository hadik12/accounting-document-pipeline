TOLERANCE_ABS = 0.5


def validate(doc_type: str, data) -> tuple[str, str]:
    if doc_type in ("invoice", "receipt"):
        if not data.line_items:
            return "needs_review", "no line items extracted"
        if data.total is None:
            return "needs_review", "no total found on the document"
        computed = round(sum(li.quantity * li.unit_price for li in data.line_items), 2)
        tolerance = max(TOLERANCE_ABS, abs(data.total) * 0.02)
        if abs(computed - data.total) > tolerance:
            return "needs_review", (
                f"line items sum to {computed:g} but the document total is {data.total:g}"
            )
        return "ok", ""
    if doc_type == "delivery_note":
        if not data.line_items:
            return "needs_review", "no delivered items extracted"
        return "ok", ""
    return "needs_review", "unrecognized document type"
