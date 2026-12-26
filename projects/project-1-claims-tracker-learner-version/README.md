# Project 1 · Claims tracker

A transit authority's claims desk receives claim forms as scans and phone photos, and staff retype every one. Turn a folder of forms into a tracker, with a list of the claims that need a person and why, ready for the desk to start its morning with.

You start this project in Session 6, which builds the same thing at small size. The project then takes it the rest of the way, the way a real one goes: get it working, get it good enough to trust, add what the desk asks for next, weigh the alternatives and the cost, and show it.

## The five parts

| Part | What you do | What it draws on |
|---|---|---|
| 1. A working tracker | Five pieces of your own in `claims.py` | Sessions 5 and 6 |
| 2. Good enough to trust | Reach three targets on all twenty forms, one measured change at a time | Sessions 3 and 5 |
| 3. Sort the claims and brief a colleague | A team, an urgency and a one-sentence summary for every claim | Sessions 1, 2 and 3 |
| 4. Service or model, and what it costs | Three forms read both ways, and the price of 1,000 forms a month | Sessions 1, 4 and 5 |
| 5. Your own documents, and a demo | Three documents of your own, then two minutes to show your tracker | Session 6 |

Most of the work is deciding and describing, not programming: a list of fields, a prompt in plain English, a rule, a sentence about what the numbers mean. The Python is a few lines at a time, and the comments in `claims.py` name the helpers that do the hard parts. When a line of code puzzles you, ask GitHub Copilot in your Codespace to explain it, or ask in class.

`python check_project.py` tells you where you stand in every part. It makes no model calls, so run it as often as you like.

## Part 1 · A working tracker

Five pieces, all in `claims.py`. Each one already works, but only just.

| Piece | What it is | Where it starts |
|---|---|---|
| 1. The claim schema | The fields a claims desk needs from the form | Three fields |
| 2. The extraction prompt | Your instructions for reading the form | One line |
| 3. Amount and date clean-up | A few lines that turn what people wrote into one number and one date format. `read_date()` from the course helper reads the dates | Handles `1250` and nothing else |
| 4. Follow-up rules | Which claims need a person, and why. A rule is an `if` and a reason. `same_number()` and `days_between()` help with the harder ones | One rule |
| 5. The accuracy check | What "right" means for each field, scored against the answer key with `same_text()` and `same_number()` from Session 5 | Two fields, compared exactly |

Part 1 is done when the first six checks of `python check_project.py` say DONE.

## Part 2 · Good enough to trust

A tracker that runs is not yet one a claims desk can rely on. Run `python run_tracker.py` on all twenty forms, read the report, and work until:

- you score at least seven of the fields you read from the form, and each is right on at least 18 of the 20 forms;
- all eight problem forms are sent to a person. The answer key names each problem under `known_problems`: no total claimed, a total that does not match its parts, no signature, and a claim filed more than two years after the incident. The report lists the ones your rules missed;
- no more than one of the twelve clean forms is sent to a person as well. A rule that flags everything catches every problem and helps no one.

Work the way Sessions 3 and 5 did: change one thing, run the tracker, read the numbers. Each time a number moves, add one line under heading 1 of `report.txt`: what was wrong, what you changed, and the number before and after. Under heading 2, say what still fails and what a person at the desk must still check by hand.

## Part 3 · Sort the claims and brief a colleague

The desk has three teams, and one rule for what is urgent.

| Team | It handles |
|---|---|
| `road` | A transit vehicle hit something or someone in the street |
| `on_board` | Something that happened on a bus, or while getting on or off one |
| `station` | Something that happened in a station or on a platform |

A claim is `urgent` when a person was hurt, and `normal` when only property was damaged.

Add three fields to your schema, with these exact names: `category`, `urgency` and `summary`. In your prompt, say in your own words what each team handles and what makes a claim urgent, as you defined the categories for the complaints in Session 2. `summary` is one sentence of 30 words or fewer that tells the colleague who picks the claim up what happened and what is claimed. Then add `category` and `urgency` to your accuracy check: the answer key holds both.

Run the tracker again. The report now ends with the follow-up list, urgent claims first, and saves it as `outputs/follow_up.csv`. Part 3 is done when category and urgency are each right on at least 18 of the 20 forms and every claim has its summary.

## Part 4 · Service or model, and what it costs

**Service or model.** Session 5 read documents three ways. No prebuilt Document Intelligence model knows this form, so the service can give you its words and tables but not named fields. See what that means on three forms, one clean copy, one filled in by hand and one phone photo:

```
python read_with_service.py form_03_hand_clean.jpg
```

It prints what the service read, then what your tracker read, then the two side by side. Under heading 3 of `report.txt`, say what the service gave you, what it could not, and which of the two you would build this tracker on, and why.

**What it costs.** `extract_claim()` in `claims.py` keeps each answer in a variable called `answer`. Add `print(answer.cost)` on the line before `return`, change a word in your prompt so that the forms are read again, and run `python run_tracker.py 3`. An answer that comes from the cache costs nothing, so only a first read shows a price. Work out what 1,000 forms a month would cost and write the figure, with your working, under heading 4. Then take the `print` out and run the full tracker once more.

## Part 5 · Your own documents, and a demo

**Your own documents.** Start the app with `streamlit run app.py` and upload three documents of your own as JPG or PNG pictures: a form, a receipt, a letter with an amount in it. Choose documents you are content to send to the model in your Azure resource: nothing with an ID number, a bank account or medical details. Your schema and prompt were written for one form. Under heading 5, say which fields survived a layout they were not written for, which did not, and the one change that would help most.

**A demo.** Be ready to show your tracker in two minutes. Under heading 6, list the three things you will show, in order. A good demo shows one form read well, one claim your rules sent to a person and why, and one thing the tracker still gets wrong.

## What is supplied

| File | What it does |
|---|---|
| `check_project.py` | Tells you what is done in each part. It makes no model calls |
| `run_tracker.py` | Reads every form into `outputs/tracker.csv`, then prints the accuracy report, how your rules did, and the follow-up list |
| `read_with_service.py` | Reads one form with Azure Document Intelligence and puts the result beside your tracker's |
| `app.py` | The web app: upload or pick a form, read it, see the tracker, download it |
| `report.txt` | The six headings you write under. It is the written half of the project |
| `data/forms` | Twenty claim forms: clean copies, office scans and phone photos, some filled in by hand |
| `data/answer_key.json` | The true values for every form, its team and urgency, and the problems a claims desk should catch on eight of them |

## How to work

Open a terminal in this folder: in the file list, right-click `project-1-claims-tracker-learner-version` and choose **Open in Integrated Terminal**. Or type `cd projects/project-1-claims-tracker-learner-version` in the terminal you have.

1. `python check_project.py` shows what is still to do.
2. Improve one piece in `claims.py`.
3. `python run_tracker.py 3` reads three forms and prints the report. Leave out the number to read all twenty: the checks for Parts 2 and 3 need a full run.
4. `streamlit run app.py` shows it working on one form at a time.

Answers are cached, so a form is only read again when you change the schema or the prompt. Reading all twenty forms for the first time takes a few minutes.

## Done when

- `python check_project.py` reports `19 of 19 checks done`.
- `report.txt` says, in your own words, what you changed, what still fails, which way of reading you would choose, what it costs, and what your own documents showed.
- You can show your tracker in two minutes.

## Take it further (optional)

None of these is needed to finish. Pick one if you have time and want more.

- **Twenty of twenty.** Take every field you score to 20 of 20, and keep the clean forms at none sent. Which form is the last to give way, and why?
- **One call or two.** Sort the claims in a second call that reads only the text of what happened, as `triage()` did in Session 2. Compare its accuracy and its cost with doing both jobs in one call.
- **A second opinion.** For the forms your rules send to a person, ask the model to write one sentence that tells the colleague what to look at first.
- **A batch of your own.** Put five forms or receipts of your own in a new folder, name it as `FORMS` at the top of `run_tracker.py`, and write the answer key for them yourself.
