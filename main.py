import argparse
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from tqdm import tqdm

import classifier
import document_loader
import excel_export
import extractors
import gemini
import validator

EMPTY_SUMMARY = {
    "counterparty": None, "number": None, "date": None, "currency": None,
    "total": None, "payment_method": None, "recipient": None, "line_item_count": 0,
}


def process_file(client, path: Path) -> dict:
    parts = document_loader.load_parts(path)
    cls = classifier.classify(client, parts)
    extractor = extractors.get_extractor(cls.doc_type)
    if extractor is None:
        return {**EMPTY_SUMMARY, "file": path.name, "doc_type": "other",
                "status": "needs_review", "reason": cls.reason or "unrecognized document"}
    data = extractor.extract(client, parts)
    status, reason = validator.validate(cls.doc_type, data)
    return {**extractor.summarize(data), "file": path.name, "doc_type": cls.doc_type,
            "status": status, "reason": reason}


def main() -> None:
    parser = argparse.ArgumentParser(description="Batch-process mixed accounting documents to Excel.")
    parser.add_argument("--input", default="test_documents", help="folder of documents (pdf/jpg/png)")
    parser.add_argument("--output", default="accounting_summary.xlsx", help="Excel output path")
    args = parser.parse_args()

    if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
        sys.stdout.reconfigure(encoding="utf-8")

    folder = Path(args.input)
    if not folder.is_dir():
        sys.exit(f"Error: '{folder}' is not a folder")
    files = sorted(p for p in folder.iterdir()
                   if p.suffix.lower() in document_loader.SUPPORTED_SUFFIXES)
    if not files:
        sys.exit(f"Error: no supported documents in '{folder}'")

    load_dotenv()
    client = gemini.make_client()

    results: list[dict] = []
    started = time.perf_counter()
    for path in tqdm(files, desc="Processing", unit="doc"):
        try:
            row = process_file(client, path)
            tqdm.write(f"  {path.name}: {row['doc_type']} [{row['status']}]")
            results.append(row)
        except gemini.QuotaExhaustedError as err:
            tqdm.write(f"\n[STOP] {err}")
            break
        except Exception as err:
            tqdm.write(f"  {path.name}: [ERROR] {err}")
            results.append({**EMPTY_SUMMARY, "file": path.name, "doc_type": "other",
                            "status": "needs_review", "reason": f"processing error: {err}"})
    elapsed = time.perf_counter() - started

    if not results:
        sys.exit("Nothing processed.")

    excel_export.write_workbook(results, Path(args.output))

    flagged = [r for r in results if r["status"] == "needs_review"]
    print(f"\nProcessed {len(results)} document(s) in {elapsed:.1f}s → {args.output}")
    counts: dict[str, int] = {}
    for r in results:
        counts[r["doc_type"]] = counts.get(r["doc_type"], 0) + 1
    print("  by type: " + ", ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    if flagged:
        print(f"  needs review ({len(flagged)}):")
        for r in flagged:
            print(f"    - {r['file']}: {r['reason']}")
    else:
        print("  all documents validated cleanly")


if __name__ == "__main__":
    main()
