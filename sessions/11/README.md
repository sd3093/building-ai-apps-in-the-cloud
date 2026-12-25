# Session 11 · Conversations, streaming and a chat app

You hold a multi-turn conversation in code, watch the message list grow, turn on streaming, compare two models on the same conversation, and run a chat app with memory.

| File | What it is |
|---|---|
| `deck.pptx` | The concept deck |
| `lesson.ipynb` | The notebook: nine steps from a forgetful model to a chat app |
| `chat_app.py` | The supplied streaming chat app with memory, a model switch and an editable system prompt |

## Key concepts

1. Model, version and deployment
2. Quota, and what a 429 means
3. How a conversation keeps its memory
4. System prompts
5. Streaming

Python you use today: lists of dictionaries as a conversation, a function that changes a list, loops over generators.

## Before you start

Use your own Foundry resource. The model switch needs the second deployment from Session 9.

## Cost

A full run makes about thirteen small model calls: about one US cent. With ten requests a minute allowed, the notebook waits once.
