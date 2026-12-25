# Project 1 · Claims tracker

A transit authority's claims desk receives claim forms as scans and phone photos, and staff retype every one. Turn a folder of forms into a tracker, with a list of the claims that need a person and why.

You start this project in Session 6, which builds the same thing at small size.

## What you write

Five pieces, all in `claims.py`. Each one already works, but only just.

Most of the work is deciding and describing, not programming. Pieces 1 and 2 are a list of fields and a prompt in plain English. Pieces 3 to 5 are a few lines of Python each, and the comments in `claims.py` name the helpers that do the hard parts. When a line of code puzzles you, ask GitHub Copilot in your Codespace to explain it, or ask in class.

| Piece | What it is | Where it starts |
|---|---|---|
| 1. The claim schema | The fields a claims desk needs from the form | Three fields |
| 2. The extraction prompt | Your instructions for reading the form | One line |
| 3. Amount and date clean-up | A few lines that turn what people wrote into one number and one date format. `read_date()` from the course helper reads the dates | Handles `1250` and nothing else |
| 4. Follow-up rules | Which claims need a person, and why. A rule is an `if` and a reason. `same_number()` and `days_between()` help with the harder ones | One rule |
| 5. The accuracy check | What "right" means for each field, scored against the answer key with `same_text()` and `same_number()` from Session 5 | Two fields, compared exactly |

## What is supplied

| File | What it does |
|---|---|
| `check_project.py` | Tells you which pieces are done. It makes no model calls |
| `run_tracker.py` | Reads every form into `outputs/tracker.csv`, then prints the accuracy report and how your rules did |
| `app.py` | The web app: upload or pick a form, read it, see the tracker, download it |
| `data/forms` | Twenty claim forms: clean copies, office scans and phone photos, some filled in by hand |
| `data/answer_key.json` | The true values for every form, and the problems a claims desk should catch on eight of them |

## How to work

Open a terminal in this folder (`cd projects/1`).

1. `python check_project.py` shows what is still to do.
2. Improve one piece in `claims.py`.
3. `python run_tracker.py 3` reads three forms and prints the report. Leave out the number to read all twenty.
4. `streamlit run app.py` shows it working on one form at a time.

Answers are cached, so a form is only read again when you change the schema or the prompt. Reading all twenty forms for the first time takes a few minutes.

## Done when

- `python check_project.py` reports `6 of 6 checks done`.
- `python run_tracker.py` puts all twenty forms in the tracker and prints the accuracy report.
- You have written three sentences in a new file called `notes.txt` in this folder: one for each of three failures the report showed you along the way, saying what went wrong and what you changed.

## Take it further (optional)

None of these is needed to finish. Pick one if you have time and want more.

- **Your own documents.** Put three forms or receipts of your own in a new folder, name it as `FORMS` at the top of `run_tracker.py`, and see how your schema and prompt cope with a layout they were not written for.
- **Service against model.** No prebuilt Document Intelligence model knows this form, so the service can give you its words and tables but not named fields. Read one form with `read_document(path, model="layout")`, as in Session 5, and put what comes back beside your `Claim` for the same form. Which would you rather build a tracker on?
- **Every known problem.** Eight of the twenty forms have a problem a person should see. Three rules catch some of them. Add rules until `run_tracker.py` reports eight of eight, without sending the clean forms to a person as well.
- **A second opinion.** For the forms your rules send to a person, ask the model to write one sentence that tells the colleague what to look at first.
- **What it costs.** `extract_claim()` in `claims.py` keeps each answer in a variable called `answer`. Add `print(answer.cost)` on the line before `return`, change a word in your prompt so that the forms are read again, and run `python run_tracker.py 3`. An answer that comes from the cache costs nothing, so only a first read shows a price. Work out what 1,000 forms a month would cost, and add the figure to `notes.txt`.
