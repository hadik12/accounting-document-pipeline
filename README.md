# accounting document pipeline

point it at a folder of mixed accounting documents - invoices, receipts and delivery notes jumbled together as pdfs or photos - and it classifies each one, extracts the fields that matter for that type, checks the numbers add up, and consolidates everything into one excel workbook, documents whose arithmetic doesn't reconcile get flagged for review instead of quietly entering the books wrong

## the problem

a bookkeeper's inbox is a pile of different documents in different formats, an invoice, a store receipt and a supplier's delivery note each need different fields captured (a delivery note has quantities but no prices), and the tedious error-prone part is transcribing them and catching the ones where the totals are wrong, 20 of these by hand is 1.5-2 hours

## what it does

a four-step pipeline, resilient to a bad file mid-batch

1. classify, gemini vision labels each document invoice / receipt / delivery_note / other
2. extract, a type-specific extractor runs, each with its own schema and prompt, delivery notes capture quantities and no prices which is exactly why one generic extractor isn't enough
3. validate, for priced documents it recomputes the line-item sum and compares to the printed total, if they disagree the document is marked needs_review with the specific discrepancy
4. consolidate, one excel workbook with a sheet per type, flagged rows highlighted, and a summary sheet (counts, totals by currency, breakdown by counterparty, the needs-review list)

tqdm progress, one bad file doesn't kill the batch, and it paces itself to the free tier

## result

ran live on a mixed batch of 6 documents, one invoice carrying a deliberate arithmetic error (line items total $3,350 but the printed total says $3,900)

![screenshot](docs/screenshot.png)

every document classified right, the right fields extracted, and the one broken invoice got caught instead of being silently mis-booked

## run it

```
pip install -r requirements.txt
cp .env.example .env          # add your GEMINI_API_KEY, free from https://ai.google.dev
python generate_test_docs.py
python main.py --input test_documents --output accounting_summary.xlsx
```

extends the invoice extractor project, generalized from one document type to a mixed batch

## files

```
main.py                 cli, batch loop, progress bar, resilient
document_loader.py      load pdf/jpg/png -> image parts (pymupdf)
classifier.py           step 1, document-type classification
extractors/             step 2, invoice / receipt / delivery_note extractors
validator.py            step 3, line-items-vs-total arithmetic check
excel_export.py         step 4, per-type sheets + summary (openpyxl)
generate_test_docs.py   renders the mixed demo batch incl the error invoice
```
