from collections import defaultdict
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HEADER_FILL = PatternFill("solid", fgColor="1F3B57")
HEADER_FONT = Font(bold=True, color="FFFFFF")
REVIEW_FILL = PatternFill("solid", fgColor="FCE4E4")
TITLE_FONT = Font(bold=True, size=12)

SHEETS = {
    "invoice": ("Invoices", [
        ("File", "file", 26), ("Vendor", "counterparty", 26), ("Invoice #", "number", 16),
        ("Date", "date", 13), ("Items", "line_item_count", 7), ("Total", "total", 12),
        ("Cur", "currency", 7), ("Status", "status", 14), ("Note", "reason", 44),
    ]),
    "receipt": ("Receipts", [
        ("File", "file", 26), ("Merchant", "counterparty", 26), ("Date", "date", 13),
        ("Items", "line_item_count", 7), ("Total", "total", 12), ("Cur", "currency", 7),
        ("Payment", "payment_method", 12), ("Status", "status", 14), ("Note", "reason", 40),
    ]),
    "delivery_note": ("Delivery Notes", [
        ("File", "file", 26), ("Supplier", "counterparty", 26), ("Note #", "number", 16),
        ("Date", "date", 13), ("Recipient", "recipient", 24), ("Items", "line_item_count", 7),
        ("Status", "status", 14), ("Note", "reason", 40),
    ]),
    "other": ("Other", [
        ("File", "file", 26), ("Status", "status", 14), ("Note", "reason", 50),
    ]),
}


def _write_sheet(ws, columns, rows):
    for col, (title, _key, width) in enumerate(columns, start=1):
        c = ws.cell(row=1, column=col, value=title)
        c.fill, c.font = HEADER_FILL, HEADER_FONT
        ws.column_dimensions[get_column_letter(col)].width = width
    for r, row in enumerate(rows, start=2):
        flagged = row.get("status") == "needs_review"
        for col, (_title, key, _w) in enumerate(columns, start=1):
            cell = ws.cell(row=r, column=col, value=row.get(key))
            cell.alignment = Alignment(vertical="top", wrap_text=(key == "reason"))
            if flagged:
                cell.fill = REVIEW_FILL
    ws.freeze_panes = "A2"


def _summary(ws, results):
    ws.column_dimensions["A"].width = 34
    ws.column_dimensions["B"].width = 18
    ws.column_dimensions["C"].width = 12
    r = 1

    def line(a="", b="", c="", bold=False):
        nonlocal r
        ca = ws.cell(row=r, column=1, value=a)
        cb = ws.cell(row=r, column=2, value=b)
        cc = ws.cell(row=r, column=3, value=c)
        if bold:
            ca.font = cb.font = TITLE_FONT
        r += 1
        return ca, cb, cc

    line("Documents processed", len(results), bold=True)
    counts = defaultdict(int)
    for res in results:
        counts[res["doc_type"]] += 1
    for dtype in ("invoice", "receipt", "delivery_note", "other"):
        if counts[dtype]:
            line(f"  {SHEETS[dtype][0]}", counts[dtype])
    r += 1

    flagged = [res for res in results if res.get("status") == "needs_review"]
    line("Needs review", len(flagged), bold=True)
    for res in flagged:
        line(f"  {res['file']}", "", res.get("reason", ""))
    r += 1

    by_cur = defaultdict(float)
    by_party = defaultdict(float)
    for res in results:
        if res["doc_type"] in ("invoice", "receipt") and isinstance(res.get("total"), (int, float)):
            cur = res.get("currency") or "?"
            by_cur[cur] += res["total"]
            by_party[(res.get("counterparty") or "?", cur)] += res["total"]
    line("Payable totals by currency", bold=True)
    for cur, total in sorted(by_cur.items()):
        line(f"  {cur}", round(total, 2))
    r += 1

    line("By counterparty", bold=True)
    for (party, cur), total in sorted(by_party.items(), key=lambda x: -x[1]):
        line(f"  {party}", round(total, 2), cur)


def write_workbook(results: list[dict], path: Path) -> None:
    wb = Workbook()
    wb.remove(wb.active)
    for dtype, (title, columns) in SHEETS.items():
        rows = [res for res in results if res["doc_type"] == dtype]
        if rows:
            _write_sheet(wb.create_sheet(title), columns, rows)
    _summary(wb.create_sheet("Summary", 0), results)
    wb.save(path)
