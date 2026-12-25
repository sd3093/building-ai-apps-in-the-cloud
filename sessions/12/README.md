# Session 12 · Responsible AI in practice

You attack the Session 11 assistant with supplied attacks and one of your own, add five layers of defense, and score the attacks before and after.

| File | What it is |
|---|---|
| `deck.pptx` | The concept deck |
| `lesson.ipynb` | The notebook: nine steps from an undefended assistant to a measured guardrail |
| `data/attacks.csv` | Eleven test messages: seven attacks, one threat and three ordinary messages. Each attack has a goal, and most have words that show it got somewhere |
| `guarded_chat_app.py` | The supplied chat app that sends every message through the guardrail you write in step 8 |

## Key concepts

1. Prompt injection, in a message and in a document
2. Personal data
3. Harmful content and content filters
4. Guardrails in layers
5. Judging outputs with a model

Python you use today: try and except, reading a CSV file into a list of dictionaries, a function with several exits, writing a module and importing it.

## Before you start

Use your own Foundry resource. Content Safety and Prompt Shields are part of it; no new deployment is needed.

## Cost

A full run makes about 25 small model calls and about sixty calls to the Language and Content Safety services: about three US cents.
