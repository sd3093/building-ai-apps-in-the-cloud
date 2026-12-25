# Session 8 · A feedback analyzer

You tag 300 customer complaints with a theme and an urgency, chart them, have the model write a brief whose every quote is checked against its source, translate it, and open it all in a dashboard.

| File | What it is |
|---|---|
| `deck.pptx` | The concept deck |
| `lesson.ipynb` | The notebook: nine steps from 300 messages to a checked brief |
| `dashboard.py` | The supplied dashboard. It reads what your notebook saves in `outputs` |
| `data/complaints_300.csv` | 300 labelled complaints with dates, channels and postcode areas |
| `data/tags_300.csv` | The model's theme and urgency for all 300. Step 3 makes it the first time it runs |

## Key concepts

1. Tag, then summarize: working through many messages in two passes
2. Grounding a summary in quotes
3. Translation
4. From results table to dashboard

Python you use today: counting values in a column, joining two tables by id, a bar chart, writing files.

## Before you start

Use your own Foundry resource from Session 4.

## Cost

A full run makes four model calls and one Translator call: about two US cents.
