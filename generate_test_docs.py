from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent / "test_documents"
W, H = 1240, 1754
MARGIN = 90
DARK, GRAY = (32, 34, 38), (108, 114, 122)


def font(size, bold=False):
    names = (["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"] if bold
             else ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"])
    for n in names:
        try:
            return ImageFont.truetype(n, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def fmt(v, symbol):
    return f"{symbol}{v:,.2f}"


@dataclass
class Doc:
    filename: str
    accent: tuple


@dataclass
class InvoiceSpec(Doc):
    title: str
    vendor: list
    bill_to: list
    number: str
    date: str
    items: list
    symbol: str
    total_override: float | None = None


@dataclass
class DeliverySpec(Doc):
    supplier: list
    number: str
    date: str
    recipient: list
    items: list


def _header(d, accent, title, left_lines, right_pairs):
    y = MARGIN
    d.text((MARGIN, y), left_lines[0], font=font(42, bold=True), fill=accent)
    yy = y + 60
    for line in left_lines[1:]:
        d.text((MARGIN, yy), line, font=font(24), fill=GRAY); yy += 32
    d.text((W - MARGIN, y), title, font=font(54, bold=True), fill=DARK, anchor="ra")
    ry = y + 82
    for label, value in right_pairs:
        d.text((W - MARGIN, ry), f"{label}: {value}", font=font(26), fill=DARK, anchor="ra"); ry += 38
    return max(yy, ry) + 24


def _party(d, y, label, lines, accent):
    d.text((MARGIN, y), label, font=font(24, bold=True), fill=accent); y += 34
    for line in lines:
        d.text((MARGIN, y), line, font=font(24), fill=DARK); y += 32
    return y + 20


def render_invoice(spec: InvoiceSpec) -> Image.Image:
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    y = _header(d, spec.accent, spec.title, spec.vendor,
                [("Invoice No", spec.number), ("Date", spec.date)])
    y = _party(d, y, "BILL TO", spec.bill_to, spec.accent)

    x0, x1 = MARGIN, W - MARGIN
    sum_r, price_r, qty_r = x1 - 16, x1 - 220, x1 - 400
    d.rectangle((x0, y, x1, y + 50), fill=spec.accent)
    cy = y + 25
    d.text((x0 + 16, cy), "Description", font=font(25, bold=True), fill="white", anchor="lm")
    d.text((qty_r, cy), "Qty", font=font(25, bold=True), fill="white", anchor="rm")
    d.text((price_r, cy), "Unit price", font=font(25, bold=True), fill="white", anchor="rm")
    d.text((sum_r, cy), "Amount", font=font(25, bold=True), fill="white", anchor="rm")
    y += 50
    computed = 0.0
    for i, (name, qty, price) in enumerate(spec.items):
        if i % 2 == 0:
            d.rectangle((x0, y, x1, y + 46), fill=(246, 248, 251))
        line_total = qty * price
        computed += line_total
        cy = y + 23
        d.text((x0 + 16, cy), name, font=font(24), fill=DARK, anchor="lm")
        d.text((qty_r, cy), f"{qty:g}", font=font(24), fill=DARK, anchor="rm")
        d.text((price_r, cy), fmt(price, spec.symbol), font=font(24), fill=DARK, anchor="rm")
        d.text((sum_r, cy), fmt(line_total, spec.symbol), font=font(24), fill=DARK, anchor="rm")
        y += 46
    d.line((x0, y, x1, y), fill=(198, 204, 212), width=2)
    y += 30
    total = spec.total_override if spec.total_override is not None else round(computed, 2)
    d.line((W - MARGIN - 520, y, W - MARGIN, y), fill=spec.accent, width=3)
    y += 16
    d.text((W - MARGIN - 360, y), "TOTAL", font=font(32, bold=True), fill=spec.accent, anchor="ra")
    d.text((sum_r, y), fmt(total, spec.symbol), font=font(32, bold=True), fill=spec.accent, anchor="ra")
    d.text((MARGIN, H - 140), "Payment due within 30 days.", font=font(22), fill=GRAY)
    return img


def render_delivery_note(spec: DeliverySpec) -> Image.Image:
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    y = _header(d, spec.accent, "DELIVERY NOTE", spec.supplier,
                [("Note No", spec.number), ("Date", spec.date)])
    y = _party(d, y, "DELIVER TO", spec.recipient, spec.accent)

    x0, x1 = MARGIN, W - MARGIN
    unit_r, qty_r = x1 - 16, x1 - 240
    d.rectangle((x0, y, x1, y + 50), fill=spec.accent)
    cy = y + 25
    d.text((x0 + 16, cy), "Item delivered", font=font(25, bold=True), fill="white", anchor="lm")
    d.text((qty_r, cy), "Quantity", font=font(25, bold=True), fill="white", anchor="rm")
    d.text((unit_r, cy), "Unit", font=font(25, bold=True), fill="white", anchor="rm")
    y += 50
    for i, (name, qty, unit) in enumerate(spec.items):
        if i % 2 == 0:
            d.rectangle((x0, y, x1, y + 46), fill=(246, 248, 251))
        cy = y + 23
        d.text((x0 + 16, cy), name, font=font(24), fill=DARK, anchor="lm")
        d.text((qty_r, cy), f"{qty:g}", font=font(24), fill=DARK, anchor="rm")
        d.text((unit_r, cy), unit, font=font(24), fill=DARK, anchor="rm")
        y += 46
    d.line((x0, y, x1, y), fill=(198, 204, 212), width=2)
    y += 40
    d.text((MARGIN, y), "No prices — goods delivered per order. Please check quantities on receipt.",
           font=font(22), fill=GRAY)
    d.text((MARGIN, y + 80), "Received by: ______________________", font=font(24), fill=DARK)
    return img


def render_receipt() -> Image.Image:
    items = [("Whole bean coffee 1kg", 2, 18.50), ("Oat milk 1L", 3, 2.20),
             ("Ceramic mug", 1, 9.90), ("Paper filters x100", 1, 4.50)]
    total = round(sum(q * p for _, q, p in items), 2)
    rw = 620
    img = Image.new("RGB", (rw, 1000), "white")
    d = ImageDraw.Draw(img)
    mono = lambda s: next((ImageFont.truetype(n, s) for n in ["consola.ttf", "cour.ttf", "DejaVuSansMono.ttf"]
                           if Path("C:/Windows/Fonts/" + n).exists()), ImageFont.load_default(s))
    big, m = mono(34), mono(24)
    y = 40
    for line, f in [("FRESHMART GROCERY", big), ("123 Market Road", m), ("Receipt #10428", m),
                    ("2026-06-22  15:07", m)]:
        d.text((rw // 2, y), line, font=f, fill="black", anchor="ma"); y += 46 if f is big else 32
    y += 10
    d.text((40, y), "-" * 40, font=m, fill="black"); y += 34
    for name, qty, price in items:
        d.text((40, y), name, font=m, fill="black"); y += 30
        d.text((rw - 40, y), f"{qty} x {price:.2f} = {qty*price:.2f}", font=m, fill="black", anchor="ra"); y += 38
    d.text((40, y), "-" * 40, font=m, fill="black"); y += 40
    d.text((40, y), "TOTAL", font=big, fill="black")
    d.text((rw - 40, y), f"${total:.2f}", font=big, fill="black", anchor="ra"); y += 56
    d.text((40, y), "PAID BY CARD", font=m, fill="black"); y += 50
    d.text((rw // 2, y), "THANK YOU!", font=m, fill="black", anchor="ma")
    return img.crop((0, 0, rw, y + 50))


INVOICES = [
    InvoiceSpec("invoice_northwind.png", (23, 62, 112), "INVOICE",
        ["Northwind Office Supplies", "4820 Market Street", "Philadelphia, PA"],
        ["Maple & Co. Accounting", "112 Chestnut Ave"], "INV-2026-0387", "2026-06-12",
        [("Copy paper A4 (box)", 4, 24.90), ("Stapler heavy-duty", 2, 18.50),
         ("Ink cartridge 305XL", 3, 34.99), ("Whiteboard markers", 5, 9.75)], "$"),
    InvoiceSpec("invoice_bergmann.pdf", (21, 96, 61), "INVOICE",
        ["Bergmann Werkzeuge GmbH", "Hauptstrasse 27", "Munchen"],
        ["Schneider Bau AG", "Industriering 4"], "RE-2026-1142", "2026-06-03",
        [("Akkuschrauber 18V", 1, 129.00), ("Schraubenset", 3, 24.50),
         ("Arbeitshandschuhe", 10, 6.90)], "EUR "),
    InvoiceSpec("invoice_atlas_ERROR.png", (90, 42, 130), "INVOICE",
        ["Atlas Web Studio", "hello@atlasweb.studio"],
        ["GreenCart e-commerce", "Berlin"], "AWS-2026-071", "2026-06-10",
        [("Landing page design", 1, 900.00), ("Frontend development", 20, 45.00),
         ("SEO audit", 1, 350.00), ("Copywriting", 6, 200.00)], "$", total_override=3900.00),
]

DELIVERIES = [
    DeliverySpec("delivery_logisted.png", (176, 96, 20),
        ["LogiSted Distribution", "Warehouse 4, Rotterdam"], "DN-88213", "2026-06-18",
        ["GreenCart e-commerce", "Berlin"],
        [("Cardboard boxes M", 200, "pcs"), ("Bubble wrap roll", 15, "roll"),
         ("Packing tape", 48, "pcs"), ("Shipping labels", 10, "pack")]),
    DeliverySpec("delivery_partsplus.pdf", (60, 60, 70),
        ["PartsPlus Supply Co.", "Unit 9, Manchester"], "PP-5567", "2026-06-20",
        ["Bergmann Werkzeuge GmbH", "Munchen"],
        [("Drill bits 5mm", 120, "pcs"), ("Steel screws M6", 30, "box"),
         ("Safety goggles", 25, "pcs")]),
]


def main() -> None:
    OUT.mkdir(exist_ok=True)
    created = []
    for spec in INVOICES:
        img = render_invoice(spec)
        _save(img, spec.filename); created.append(spec.filename)
    _save(render_receipt(), "receipt_freshmart.png"); created.append("receipt_freshmart.png")
    for spec in DELIVERIES:
        _save(render_delivery_note(spec), spec.filename); created.append(spec.filename)
    print("Created in test_documents/:")
    for name in created:
        print(f"  - {name}")


def _save(img: Image.Image, filename: str) -> None:
    path = OUT / filename
    if path.suffix == ".pdf":
        img.save(path, "PDF", resolution=150)
    else:
        img.save(path)


if __name__ == "__main__":
    main()
