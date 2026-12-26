# Syllabus: Building AI Applications in the Cloud

Ten weeks, twenty live sessions, three projects. You start with one call to a language model and finish with an assistant that answers questions from real documents and shows its sources.

## At a glance

| Instructor | Sohbet Dovranov |
|---|---|
| **When** | Tuesdays and Thursdays, 6:00–9:00 PM Eastern, from December 15, 2026. No class December 25 – January 1 |
| **Who it is for** | Beginners. No programming, cloud or AI background needed |
| **Where you work** | GitHub Codespaces, in your browser. You can also use VS Code on your own computer |
| **Each session** | A concept deck, then a notebook that runs top to bottom and ends with something that works. The last step is yours: your own text, photo, question or rule |
| **What you need** | A free GitHub account, and the Azure settings line your instructor emails you. No credit card and no Azure account |

## Schedule

| Week | Session | Date | Topic | Project |
|---|---|---|---|---|
| 1 | [1](#session-1-your-first-ai-call) | Tue, Dec 15 | Your first AI call | |
| 1 | [2](#session-2-triage-fifty-complaints) | Thu, Dec 17 | Triage fifty complaints | |
| 2 | [3](#session-3-from-one-call-to-a-reliable-workflow) | Tue, Dec 22 | From one call to a reliable workflow | |
| 2 | [4](#session-4-your-own-resource-and-the-right-service-for-the-job) | Thu, Dec 24 | Your own resource, and the right service for the job | |
| | | Dec 25 – Jan 1 | *Holiday break* | |
| 3 | [5](#session-5-three-ways-to-read-a-document) | Tue, Jan 5 | Three ways to read a document | |
| 3 | [6](#session-6-a-claims-tracker) | Thu, Jan 7 | A claims tracker | **Project 1 starts** |
| 4 | [7](#session-7-service-or-model-measuring-customer-language) | Tue, Jan 12 | Service or model? Measuring customer language | |
| 4 | [8](#session-8-a-feedback-analyzer) | Thu, Jan 14 | A feedback analyzer | |
| 5 | [9](#session-9-how-language-models-work-and-choosing-one) | Tue, Jan 19 | How language models work, and choosing one | |
| 5 | [10](#session-10-prompt-engineering-with-accuracy-as-the-judge) | Thu, Jan 21 | Prompt engineering, with accuracy as the judge | |
| 6 | [11](#session-11-conversations-streaming-and-a-chat-app) | Tue, Jan 26 | Conversations, streaming and a chat app | |
| 6 | [12](#session-12-responsible-ai-in-practice) | Thu, Jan 28 | Responsible AI in practice | |
| 7 | [13](#session-13-structured-outputs-tools-and-conversation-design) | Tue, Feb 2 | Structured outputs, tools and conversation design | |
| 7 | [14](#session-14-the-resume-and-job-match-coach) | Thu, Feb 4 | The resume and job-match coach | **Project 2 starts** |
| 8 | [15](#session-15-embeddings-and-vector-search) | Tue, Feb 9 | Embeddings and vector search | |
| 8 | [16](#session-16-azure-ai-search) | Thu, Feb 11 | Azure AI Search | |
| 9 | [17](#session-17-ingestion-reading-and-chunking) | Tue, Feb 16 | Ingestion: reading and chunking | |
| 9 | [18](#session-18-answers-with-sources) | Thu, Feb 18 | Answers with sources | |
| 10 | [19](#session-19-the-policy-assistant) | To be confirmed | The policy assistant | **Project 3 starts** |
| 10 | [20](#session-20-showcase-tools-cost-and-clean-up) | To be confirmed | Showcase: tools, cost and clean-up | **Project 3 demo** |

Dates from January on are planned and can move. Your Codecademy dashboard has the final date, time and Zoom link for every session.

Sessions are added to the course as we go. When a new one is out, run `python -m bootcamp update` in the terminal to get it.

---

## Week 1: Foundations

### Session 1: Your first AI call

**You build:** a summarizer that turns any long text into three bullet points and prints what the call cost.

- What the cloud is, and why AI runs there
- What a language model does, and what it does not do
- APIs, endpoints and keys: how your code reaches a model
- Prompts: a task, a format and the material
- Tokens, and pricing a call

**Python:** variables, strings, f-strings, reading an error\
**Azure:** GPT-5 mini\
**Your turn:** summarize a text of your own

### Session 2: Triage fifty complaints

**You build:** a `triage()` function that sorts customer complaints by category and urgency, scored against their labels.

- Lists and dictionaries: the shape of AI results
- Loops, conditions and functions
- Requests per minute, and sending ten messages in one request
- Accuracy, and what the mistakes tell you
- The terminal, Git and GitHub

**Python:** lists, dictionaries, `for`, `if`, functions, a pandas table\
**Azure:** GPT-5 mini\
**Your turn:** write a complaint and see how your function sorts it

## Week 2: Reliable code and Azure

### Session 3: From one call to a reliable workflow

**You build:** `triage.py`, a script that survives bad answers and errors, and reports accuracy, cost and failures on 500 complaints.

- Requests and responses
- Status codes: what 401, 404 and 429 mean
- JSON, and checking what comes back
- Caching: paying for each answer once
- Notebooks against scripts

**Python:** JSON, files, `try` / `except`, running a script from the terminal\
**Azure:** GPT-5 mini\
**Your turn:** change the script's prompt or its report, and run it again

### Session 4: Your own resource, and the right service for the job

**You build:** a side-by-side comparison of Azure Translator and the language model, then a call that reads a photo.

- Subscription, resource group, resource and deployment
- Regions and quota
- Cost and budgets
- The Azure AI service menu: which service fits which job
- Images as input to a language model

**Python:** dictionaries as lookup tables, timing code, a small report\
**Azure:** Translator, Language, GPT-5 mini\
**Your turn:** ask the model about a photo of your own\
**Before class:** paste the settings line from your instructor's email with `python -m bootcamp setup`

## Week 3: Reading documents

### Session 5: Three ways to read a document

**You build:** `extract()`, which turns a photographed invoice or receipt into a checked record, scored on twenty documents.

- OCR, layout and named fields: three levels of reading
- Prebuilt invoice and receipt models
- Schemas: telling a model which fields you want
- Scoring extraction against an answer key

**Python:** classes as schemas, functions that return records, a table of results\
**Azure:** Document Intelligence, GPT-5 mini\
**Your turn:** read a receipt or invoice of your own

### Session 6: A claims tracker

**You build:** a tracker for twelve damage claim forms, with rules that decide which claims need a person, running in a small web app. **Project 1 starts here.**

- From one document to a batch
- Validation rules and human review
- How a small web app works: inputs, outputs, rerun
- The Project 1 brief

**Python:** writing a module, importing your own functions, optional values, rules as functions\
**Azure:** GPT-5 mini\
**Your turn:** add a third follow-up rule

## Week 4: Understanding customers

### Session 7: Service or model? Measuring customer language

**You build:** a scoreboard of Azure Language against the language model on 200 complaints, over four jobs: language, personal data, urgency and your own categories.

- Overall sentiment against opinions about one thing
- Entities, personal data and redaction
- Specialist service or language model: what each is good at
- Scoring both on the same labelled data

**Python:** a loop that sorts mistakes by kind, a table of scores, a bar chart\
**Azure:** Language, GPT-5 mini\
**Your turn:** give both the same message, mixing praise and a problem

### Session 8: A feedback analyzer

**You build:** a dashboard over 300 complaints: themes, a chart, and a brief whose every quote is checked against its source.

- Tag, then summarize: working in two passes
- Finding a pattern that no single message states
- Grounding a summary in quotes
- Translation
- From results table to dashboard

**Python:** `value_counts`, merging tables, bar charts, writing files\
**Azure:** GPT-5 mini, Translator\
**Your turn:** write a brief for one slice of the data

## Week 5: How language models work

### Session 9: How language models work, and choosing one

**You build:** a table that compares two models on quality, speed and cost, after making a model fail three ways and fixing each one.

- Tokens and next-token prediction
- The context window
- Why models give confident wrong answers
- Three fixes: put the facts in the prompt, narrow the choices, let code do the sums
- Model size against cost and speed

**Python:** comparing answers, a results table, one function over two models\
**Azure:** GPT-5 mini, GPT-5.4 mini\
**Your turn:** choose a model for a task of your own

### Session 10: Prompt engineering, with accuracy as the judge

**You build:** `evaluate(prompt, dataset)`, which scores a prompt, and a chart of what each technique adds.

- Six techniques: clear task, context, delimiters, output format, examples, role
- Development and held-out test sets
- Accuracy as the judge of a prompt

**Python:** a prompt template with a slot, a dictionary of scores, a bar chart\
**Azure:** GPT-5 mini\
**Your turn:** change the prompt to fix three messages it got wrong, and keep the change only if the score goes up

## Week 6: Chat apps and safety

### Session 11: Conversations, streaming and a chat app

**You build:** a chat app with memory, a system prompt, streaming answers and a switch between two models.

- Model, version and deployment
- Quota, and handling a 429
- How a conversation keeps its memory, and what that costs
- System prompts
- Streaming

**Python:** a conversation as a list of dictionaries, loops over generators\
**Azure:** GPT-5 mini, GPT-5.4 mini\
**Your turn:** write and test a system prompt for a different assistant

### Session 12: Responsible AI in practice

**You build:** a guardrail with five layers around last session's assistant, scored on the same attacks before and after.

- Prompt injection, in a message and in a document
- Keeping personal data out
- Harmful content and content filters
- Guardrails in layers
- Judging outputs with a model

**Python:** a function with several exits, reading a CSV into dictionaries, writing and importing a module\
**Azure:** Content Safety, Prompt Shields, Language, GPT-5 mini\
**Your turn:** write a new attack and try to get it through

## Week 7: Assistants you can check

### Session 13: Structured outputs, tools and conversation design

**You build:** an extractor that turns a job posting into a checked record, and an assistant that calls your own Python function.

- Schemas: fields, types, allowed values, lists inside a record
- Validation: what a schema cannot guarantee
- Grounding with quotes
- Tool calling: the model asks your code to act
- Persona, scope and refusals

**Python:** classes with typed fields, `Literal` and `Optional`, docstrings\
**Azure:** GPT-5 mini\
**Your turn:** give the assistant a second tool

### Session 14: The resume and job-match coach

**You build:** a report that matches a sample resume to a job posting, with a quote as evidence for each match and a score that shows its working. **Project 2 starts here.**

- Keyword match against meaning match
- Evidence and quoting
- An explainable score
- Honest rewriting: no invented experience
- The Project 2 brief

**Python:** reading a PDF, counting shared words, a dictionary of weights, a loop that adds up a score\
**Azure:** GPT-5 mini\
**Your turn:** check a line from your own resume against a requirement, then open Project 2

## Week 8: Search

### Session 15: Embeddings and vector search

**You build:** a search by meaning over a 253-page library, and a first answer that names its page.

- Why a model needs retrieval
- Embeddings: a text's meaning as a list of numbers
- Similarity between two texts
- Keyword search against semantic search, on forty questions

**Python:** lists of numbers, a loop that multiplies and adds, picking the top scores, a scatter chart\
**Azure:** text-embedding-3-small, GPT-5 mini\
**Your turn:** ask the library three questions, one it cannot answer

### Session 16: Azure AI Search

**You build:** a search over the full library on a real search service, run four ways and measured on forty test questions.

- A search service, its indexes and their fields
- Keyword search (BM25), vector search and hybrid search
- Filters
- Semantic ranking
- Hit rate: choosing a search method by measurement

**Python:** a list of records, a loop over two lists, a grouped table\
**Azure:** Azure AI Search, text-embedding-3-small\
**Your turn:** compare the search methods on a question of your own

## Week 9: Answers from documents

### Session 17: Ingestion: reading and chunking

**You build:** a fair comparison of different ways to cut a library into searchable pieces, and a clear picture of how documents get into an index.

- Reading documents: text and layout
- Chunks, size and overlap
- Three ways to cut a library, compared fairly
- Keeping each piece's heading
- The ingestion pipeline, and what happens when a document changes

**Python:** slicing lists, a dictionary of lists\
**Azure:** Document Intelligence, Azure AI Search, text-embedding-3-small\
**Your turn:** pick the cut you would use, and back it with the numbers

### Session 18: Answers with sources

**You build:** a chat app that answers with numbered sources, and a scorecard that shows how often it is right.

- Retrieval-augmented generation (RAG)
- Citations, checked in code
- Knowing when not to answer
- The scorecard
- Telling a retrieval failure from a generation failure

**Python:** an f-string that builds a long prompt, a function that finds the cited numbers, rows with true and false checks\
**Azure:** Azure AI Search, text-embedding-3-small, GPT-5 mini\
**Your turn:** test it on three questions, one the library cannot answer

## Week 10: Capstone

### Session 19: The policy assistant

**You build:** the first version of your capstone: an assistant that answers from two real government guides, and a baseline scorecard to beat. **Project 3 starts here.**

- Working with real documents
- Taking a baseline before you change anything
- Writing test questions that code can check
- Logging every answer
- From a notebook to a product: a host and its secrets

**Python:** running a script from a notebook, reading a log into a table\
**Azure:** Azure AI Search, text-embedding-3-small, GPT-5 mini\
**Your turn:** make one change, and predict what it will do to the score\
**Before Session 20:** finish the five pieces, write your fifteen test questions, and bring your scorecard and one failure you can explain

### Session 20: Showcase: tools, cost and clean-up

**You build:** an agent that chooses its own tools, a monthly cost estimate for your project, and a one-page report. Then you present your capstone.

- Agents: a model that chooses its tools
- A fixed pipeline against an agent
- What a running app costs
- Writing up a project
- Cleaning up what you no longer need

**Python:** functions with docstrings as tools, dates, a report built from an f-string\
**Azure:** Azure AI Search, text-embedding-3-small, GPT-5 mini\
**Your turn:** a five-minute demo: one real question answered, one declined, and your scorecard

---

## Projects

Each project has five parts. Part 1 is a working starter with five weak pieces to improve. Parts 2 to 5 take it to something you could hand over: targets to reach and measure, one more skill from earlier sessions, a decision about method and cost, and your own material with a short demo. Each project comes with a brief, a report to fill in, and `check_project.py`, which tells you what is done in every part. Most of the work is deciding and describing: a schema, a prompt, a rule, a test question, a sentence about what the numbers mean. The Python you write is a few lines at a time, and the course helper does the hard parts. Each brief ends with an optional "Take it further" list for anyone who wants more.

### Project 1: Claims tracker

*Starts in Session 6.* A transit authority's claims desk retypes every form by hand. Turn twenty forms (clean copies, scans and phone photos, some handwritten) into a tracker, with a list of the claims that need a person and why.

- **Part 1, a working tracker:** the claim schema, the extraction prompt, amount and date clean-up, the follow-up rules, the accuracy check
- **Part 2, good enough to trust:** seven fields right on at least 18 of the 20 forms, all eight problem forms caught, and a line in your report for each change that moved a number
- **Part 3, sort and brief:** the team that handles each claim, its urgency, and a one-sentence summary for a colleague
- **Part 4, service or model, and cost:** three forms read both ways, and the price of 1,000 forms a month
- **Part 5, your own documents and a demo:** three documents of your own, then two minutes to show your tracker
- **Done when:** all nineteen checks pass and your report says what you changed, what still fails, which way of reading you would choose, what it costs and what your own documents showed
- **Optional:** every field right on every form, sorting in a second call, a note on what to look at first, a batch of your own with its answer key

### Project 2: Resume and job-match coach

*Starts in Session 14.* Check a resume against a job posting, requirement by requirement, with evidence, a score a person can follow, and rewrites that invent nothing.

- **Part 1, a working coach:** the requirements schema, the evidence-matching prompt, the quote check, the score, the rewrite prompt
- **Part 2, a report you can trust:** your scores put all six sample pairs in the order a careful reader did, and your report has a line for each change that moved a result
- **Part 3, a coach that cannot be told what to say:** contact details stay out of the model, and a sentence planted in a resume does not move the score
- **Part 4, which model, and cost:** the six pairs with two models, and the price of 100 reports
- **Part 5, your own resume and a demo:** your resume against two real postings, then two minutes to show your coach
- **Done when:** all seventeen checks pass and your report says what you changed, what the coach still gets wrong, what the safeguard tests showed, which model you would use and what you learned about your own resume
- **Optional:** a question before each rewrite, a follow-up chat, harder planted sentences of your own, a sample pair of your own

### Project 3: Policy assistant (capstone)

*Starts in Session 19, presented in Session 20.* Build an assistant that answers from two real government guides, 181 pages in all. It cites the page, says so when the guides do not hold the answer, and comes with a scorecard.

- **Part 1, a working assistant:** the choice of chunking, the retrieval, the grounded prompt, fifteen test questions, the checks
- **Part 2, better than where it started:** at least four scored runs on two cuts and two ways of retrieving, the best one kept, and three failures named as retrieval or generation
- **Part 3, follow-up questions:** a prompt that makes a follow-up into a question the search can use, tested on three of your own
- **Part 4, which model, and cost:** your questions with two models, and the price of 1,000 questions a month
- **Part 5, hand it over:** the one-page report from Session 20, finished, and two minutes to show your assistant
- **Done when:** all sixteen checks pass, your scorecard runs on your own questions, and the app answers a question, follows a follow-up and declines a question the guides cannot answer
- **Optional:** put the app on the web, search one guide at a time, a colleague's questions, give the assistant a tool

---

Larkfield Home, the claim forms and the sample resumes are invented for this course. Projects 2 and 3 also use real public documents. Topics may shift a little to fit the class.
