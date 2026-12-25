# Session 10 · Prompt engineering, with accuracy as the judge

You build an `evaluate(prompt, dataset)` harness, add six prompt techniques one at a time to a routing task, chart what each one adds, and prove the best prompt on a held-out test set.

| File | What it is |
|---|---|
| `deck.pptx` | The concept deck |
| `lesson.ipynb` | The notebook: ten steps from a one-line prompt to a tested best prompt |
| `data/routing_dev.csv` | Sixty labelled messages for tuning. The notebook uses the first twenty |
| `data/routing_test.csv` | Eighty labelled messages held out for the final test. The notebook uses the first forty |

## Key concepts

1. The six techniques: clear task, context, delimiters, output format, examples, role
2. Development and held-out test sets
3. Accuracy as the judge of a prompt

Python you use today: a prompt template with a `{messages}` slot, a dictionary of scores, a bar chart.

## Before you start

Use your own Foundry resource.

## Cost

A first run makes about twenty model calls and takes two to three minutes at ten requests a minute, for about three US cents. Every answer is cached, so later runs are instant and free unless you change a prompt.
