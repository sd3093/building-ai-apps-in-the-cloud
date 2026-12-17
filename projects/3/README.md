# Project 3 · The policy assistant

People ask HR the same questions again and again, and the answers sit in long official guides that few people read. Build an assistant that answers from the guides, cites the page each fact came from, says so when the guides do not hold the answer, and comes with a scorecard that shows how well it works.

This is the capstone. You start it in Session 19 and present it in Session 20. Everything in it was built once in Sessions 15 to 18, on the Larkfield library. Here the documents are real.

## The documents

Two guides published by the United States Office of Personnel Management for federal employees and their agencies. They are works of the United States government and in the public domain. Together they run to 181 pages.

| File in `documents` | What it is | Edition |
|---|---|---|
| `leave_handbook_childbirth_adoption_foster_care.pdf` | Handbook on Leave and Workplace Flexibilities for Childbirth, Adoption, and Foster Care | April 2025, 144 pages |
| `telework_and_remote_work_guide.pdf` | Guide to Telework and Remote Work in the Federal Government | December 2025, 37 pages |

They are official documents, printed here as published. The assistant you build reports what they say. It does not judge the policies in them, and neither does the course.

You may use documents of your own instead: put the PDFs in `documents` and take the two guides out. Choose documents you are allowed to send to a cloud service.

## What you write

Five pieces. Four are in `assistant.py` and one is a file. Each one already works, but only just.

| Piece | What it is | Where it starts |
|---|---|---|
| 1. The chunking | How each page is cut into the pieces that are stored and searched | One piece for each page |
| 2. Retrieval | Which records the model may read for a question | One keyword match |
| 3. The grounded prompt | Your instructions for answering from the sources, with citations | One line |
| 4. The test questions | `questions.csv`: fifteen questions, at least three of which the documents cannot answer | Three questions, to show the format |
| 5. The checks | Code that decides whether an answer's quote was retrieved and cited, and whether the assistant declined | One exact comparison |

### Piece 4 in detail

Each line of `questions.csv` is one test question.

| Column | What goes in it |
|---|---|
| `question` | The question, in the words a colleague would use, not the document's |
| `expected` | The answer you expect, short and factual |
| `document` | The file that holds the answer |
| `page` | The page of the PDF that holds it, counting the first page as 1. This is not the number printed on the page |
| `quote` | A few words copied from that page that hold the answer |

For a question the documents cannot answer, fill in `question` only. Open the PDFs and write the questions yourself: a test you did not write is a test you cannot trust.

## What is supplied

| File | What it does |
|---|---|
| `check_project.py` | Tells you which pieces are done. It makes no model calls |
| `ingest.py` | Reads the PDFs, cuts each page with your piece 1, and uploads the records to your index. `python ingest.py --only telework_and_remote_work_guide.pdf` does one document, for a quick experiment |
| `run_scorecard.py` | Asks every test question and prints the scorecard |
| `engine.py` | Answers a question with your pieces, and writes each answer to `outputs/log.jsonl`. Read it to see where each piece is used |
| `app.py` | The web app: a chat page that shows the sources under each answer |
| `get_documents.py` | Fetches a fresh copy of the two guides from opm.gov |
| `deploy/` | Two scripts for putting the app on the web. `selfcheck.py` says whether the app has its settings, its records and a model that answers. `make_secrets.py` writes those settings in the form the hosting service takes |
| `requirements.txt` | The packages the app needs on the web. The hosting service reads it. Your Codespace does not |

## How to work

Open a terminal in this folder (`cd projects/3`).

1. `python check_project.py` shows what is still to do.
2. `python ingest.py` puts the documents into your index. Run it again after every change to piece 1. A full run embeds about 80,000 tokens, which takes a few minutes on a small embedding deployment. The script tells you when it is waiting.
3. Write your test questions before you improve anything else. They are how you will know a change helped.
4. `python run_scorecard.py` prints the scorecard and saves it in `outputs/`.
5. Change one piece, run the scorecard again, and keep the change only if the numbers say so.
6. `streamlit run app.py` shows the assistant as an app.

Your records go into the same index as your session work, under the name `project3`, so nothing from earlier sessions is disturbed. Answers are cached: a scorecard run asks the model only about what has changed.

## When Azure refuses a question

Azure runs a content filter on every request, as you saw in Session 12. It reads the question and the sources together, and real documents can set it off. The telework guide quotes a law about viewing pornography on a government computer (pages 10, 16 and 25). A question that retrieves two of those passages at once can be refused, although nothing in it is improper: the filter cannot tell a rule about a subject from the subject itself.

Your app does not crash when this happens. The assistant says that it has no answer, the scorecard counts the question as wrong and names it, and the log records that it was refused. What you can change is what you retrieve. When this project was tested, five sources were refused together and each of the five passed alone. The filter's settings belong to the Azure resource, not to your code. If it happens to you, it belongs in your report.

## Done when

- `python check_project.py` reports five of five pieces done.
- Your scorecard runs on fifteen questions of your own, and you can say what each number means.
- You can show one failure, say whether it is a retrieval failure or a generation failure, and say what you would try next.
- The app answers a question, shows its sources, and declines a question the documents cannot answer.

## Optional extras

- Put the app on the web, so that someone else can try it. The last section of this page has the steps.
- Give the assistant a tool, as Session 20 does, so it can search twice or do a sum.
- Add a filter so a question about telework searches only the telework guide.
- Rewrite a follow-up question, such as "and for adoption?", into a full question before searching.

## Putting the app on the web (optional)

Your Codespace is yours alone. To let a colleague try the assistant, the app has to run somewhere they can reach. Streamlit, which makes the library your app is built with, runs small apps free of charge at [share.streamlit.io](https://share.streamlit.io), straight from a GitHub repository. Session 19 explains the idea. These are the steps.

Three things to know first:

- The app gets a public address. Anyone who has it can open the page, so the app asks for an **access code** before it answers anything.
- Every question asked there is paid for by your Azure resource, exactly as in your Codespace.
- The host runs the code that is in your repository on GitHub. Your keys are not in that code. You hand them to the host as **secrets**, in a box only you can see.

1. Check the app. `python deploy/selfcheck.py` should find all six settings, your records and a model that answers.
2. Send your project to GitHub, as you did in Session 2. The host needs two folders: this project, and the course helper in `bootcamp`. From the top folder of the course:

   ```
   git add projects/3 bootcamp
   git commit -m "Project 3: my policy assistant"
   git push
   ```

3. Write the secrets. Back in `projects/3`, run `python deploy/make_secrets.py`. It writes `outputs/streamlit_secrets.toml` and prints your access code. The file holds your two keys, so stop sharing your screen before you open it. Git ignores the `outputs` folder, so the file cannot reach GitHub.
4. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with your GitHub account. The first time, it asks for permission to see your repositories. Click **Create app**, then **Deploy a public app from GitHub**.
5. Fill in three boxes. **Repository** is your own copy of the course. **Branch** is `main`. **Main file path** is `projects/3/app.py`.
6. Click **Advanced settings**. Set **Python version** to 3.12, the version your Codespace uses. Open `outputs/streamlit_secrets.toml`, copy everything in it, paste it into the **Secrets** box and click **Save**.
7. Click **Deploy**. The first start takes a few minutes, while the host installs the packages listed in `requirements.txt`.
8. Open the address the host gives you, type your access code and ask a question. Then delete `outputs/streamlit_secrets.toml`.

When you change the app later, commit and push again: the host picks up the new code by itself. Your records are in your Azure index, not on the host, so `python ingest.py` changes what the web app can find straight away.

To take the app down, go to share.streamlit.io, click the three dots next to your app and choose **Delete**. Do that when the course ends, or sooner if the access code gets around.
