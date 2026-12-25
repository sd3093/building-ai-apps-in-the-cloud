# Session 5 · Three ways to read a document

You read photographed invoices and receipts three ways, write `extract(document)` to return a checked record, and score a prebuilt service against the language model on twenty documents.

| File | What it is |
|---|---|
| `deck.pptx` | The concept deck |
| `lesson.ipynb` | The notebook: nine steps from OCR to a scoreboard |
| `data/documents/` | Twenty synthetic invoices and receipts: clean, scanned and photographed. A few carry everyday problems, such as a deposit already paid or a date written as numbers only |
| `data/answer_key.json` | The true values for every document |
| `data/extraction_results_20.csv` | Scores for both approaches on all twenty. Step 8 makes it the first time it runs |

## Key concepts

1. OCR, layout and named fields: three levels of reading a document
2. Prebuilt invoice and receipt models
3. Schemas: telling a model which fields you want
4. Scoring extraction against an answer key

Python you use today: a class as a schema, functions that return records, a table of results.

## Before you start

Use your own Foundry resource from Session 4. It serves Document Intelligence with the same endpoint and key.

## Cost

A full run makes about eleven model calls with images and about ten Document Intelligence calls: roughly ten US cents.
