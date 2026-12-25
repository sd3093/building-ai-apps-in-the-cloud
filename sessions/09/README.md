# Session 9 · How language models work, and choosing one

You count tokens, trigger and fix three ways an answer goes wrong, meet a second model and choose between the two with a table of quality, speed and cost.

| File | What it is |
|---|---|
| `deck.pptx` | The concept deck |
| `lesson.ipynb` | The notebook: eight steps from counting tokens to choosing a model |
| `data/hard_complaints.csv` | Ten deliberately awkward complaints with their labels |

## Key concepts

1. Tokens
2. Next-token prediction
3. The context window
4. Why models give confident wrong answers
5. Model size against cost and speed

Python you use today: comparing two answers, a results table, running one function over two models.

## Before you start

Use your own settings line. Your resource already has the second model this session compares, `gpt-5.4-mini`.

## Cost

A full run makes about sixteen small model calls: about one US cent. With ten requests a minute allowed, the notebook waits once.
