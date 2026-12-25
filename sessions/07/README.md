# Session 7 · Service or model? Measuring customer language

You run Azure Language and the language model on the same customer complaints and score both against labels, for four jobs: language, personal data, urgency and your own categories.

| File | What it is |
|---|---|
| `deck.pptx` | The concept deck |
| `lesson.ipynb` | The notebook: nine steps to a measured comparison |
| `data/complaints_200.csv` | 200 labelled complaints, some in Spanish, some with fictional contact details |
| `data/comparison_200.csv` | Both contenders' answers on all 200. Step 7 makes it the first time it runs |

## Key concepts

1. Overall sentiment against opinions about one aspect
2. Entities, personal data and redaction
3. Specialist service or language model: what each is good at
4. Scoring both against a labelled dataset

Python you use today: a loop that sorts mistakes by kind, a table of scores, and a bar chart.

## Before you start

Use your own Foundry resource from Session 4. It serves Azure Language with the same endpoint and key.

## Cost

A full run makes about five model calls and about 25 Language requests: a few US cents.
