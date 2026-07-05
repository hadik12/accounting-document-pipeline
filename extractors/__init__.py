from . import delivery_extractor, invoice_extractor, receipt_extractor

EXTRACTORS = {
    invoice_extractor.DOC_TYPE: invoice_extractor,
    receipt_extractor.DOC_TYPE: receipt_extractor,
    delivery_extractor.DOC_TYPE: delivery_extractor,
}


def get_extractor(doc_type: str):
    return EXTRACTORS.get(doc_type)
