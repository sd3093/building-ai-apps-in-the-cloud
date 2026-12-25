# Session 13 · Structured outputs, tools and conversation design

You turn a job posting into a checked record with a nested schema and verified quotes, then give an assistant a Python function to call and set its scope.

| File | What it is |
|---|---|
| `deck.pptx` | The concept deck |
| `lesson.ipynb` | The notebook: nine steps from a job posting to an assistant with a tool |
| `data/postings/` | Three job postings from the fictional retailer, written for this course |
| `data/orders.csv` | Six fictional orders for the order_status tool to look up |

## Key concepts

1. Schemas: fields, types and allowed values
2. Validation
3. Grounding with quotes
4. Tool calling: the model asks your code to act
5. Persona, scope and refusals

Python you use today: a class with typed fields, fields that take only listed values or may be empty, a list of records, a function with a docstring.

## Before you start

Use your own Foundry resource. No new deployment is needed.

## Cost

A full run makes about fifteen small model calls: about two US cents.
