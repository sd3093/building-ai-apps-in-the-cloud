# Session 6 · Project 1 kickoff: a claims tracker

You read delivery damage claim forms into checked records, add rules that decide which claims need a person, build a tracker for twelve forms, and run it in a small web app.

| File | What it is |
|---|---|
| `deck.pptx` | The concept deck |
| `lesson.ipynb` | The notebook: nine steps from one form to a tracker in a web app |
| `app.py` | The supplied web app. It imports the `my_claims.py` file your notebook writes |
| `data/claims/` | Twelve synthetic claim forms: scanned and photographed, a third filled in by hand. A few carry everyday problems, such as an empty amount box or a crossed-out figure |
| `data/answer_key.json` | The true values for every form |
| `data/tracker_results_12.csv` | The tracker for all twelve forms. Step 6 makes it the first time it runs |

## Key concepts

1. From one document to a batch
2. Validation rules and human review
3. How a small web app works: inputs, outputs, rerun
4. The Project 1 brief

Python you use today: writing a module, importing your own functions, optional values, rules as functions.

## Before you start

Use your own Foundry resource from Session 4.

## Cost

A full run makes about six model calls with images: roughly two US cents.
