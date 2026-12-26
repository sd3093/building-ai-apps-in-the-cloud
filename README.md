# Building AI Applications in the Cloud

Course materials for the ten-week bootcamp, built on Microsoft Azure. This repository holds the sessions and projects released so far.

## Setup

You can run the course in your browser or on your own computer. Use the browser unless you have a reason not to: nothing is installed on your machine, and everyone in the class sees the same thing.

### In your browser, with GitHub Codespaces

1. **Open the project.**
   1. Sign in to [GitHub](https://github.com). A free account is enough.
   2. At the top right of this page, click **Fork**, then **Create fork**. That makes your own copy of the course.
   3. On your copy, click the green **Code** button. Find **Codespaces**, which may be under a tab named **Cloud**, and click **Create codespace on main**.
   4. Wait about three minutes while it installs everything. This happens once. When it asks whether you trust the authors of the files in this folder, click **Trust Folder & Continue**. You now have the whole course in a browser tab.
2. **Add your settings.** Click in the terminal at the bottom of the window, type this and press Enter:

   ```
   python -m bootcamp
   ```

   It asks for your settings. Paste the line your instructor sent you and press Enter. Nothing appears while you paste: that keeps the key off your screen. If the browser asks whether the page may see your clipboard, choose **Allow**.
3. **Start.** The check ends with `All good`. In the list of files on the left, open `sessions`, then `01`, then `lesson.ipynb`. Click the first gray code cell and press **Shift + Enter**. If it asks you to select a kernel, choose **Python Environments**, then **Python 3.12**.

To come back another day, go to [github.com/codespaces](https://github.com/codespaces) and open the same Codespace. Your work is still there.

### On your own computer

1. **Install two programs.** [Python](https://www.python.org/downloads/) 3.10 or newer: on Windows, tick **Add python.exe to PATH** on the installer's first screen. And [Visual Studio Code](https://code.visualstudio.com): in its Extensions view, install **Python** and **Jupyter**.
2. **Get the course.** On this page click the green **Code** button, then **Download ZIP**, which may be under a tab named **Local**. Unzip it into a folder that does not sync to the cloud: your home folder is fine, and OneDrive, Google Drive and iCloud folders are not. In VS Code choose **File → Open Folder** and pick the unzipped folder.
3. **Install and check.** In VS Code choose **Terminal → New Terminal**, type the line for your system and press Enter:

   ```
   python3 install.py        Mac or Linux
   py install.py             Windows
   ```

   It installs the course's packages into this folder only, asks for the settings line from your instructor, and checks your connection.
4. **Start.** When it ends with `All good`, open `sessions/01/lesson.ipynb` and run the first cell. When it asks you to select a kernel, choose **Python Environments**, then **.venv**.

### The three commands

| Command | What it does |
|---|---|
| `python -m bootcamp` | Checks your connection and says what to fix |
| `python -m bootcamp setup` | Saves new settings: paste the line and press Enter |
| `python -m bootcamp update` | Gets the latest version of the course: new sessions, new projects and fixes. Your own work is never replaced. See [Getting updates](#getting-updates) |

Your settings are saved in a file named `.env` at the top of the course folder. It stays on your machine and is never uploaded.

### If something goes wrong

| What you see | What to do |
|---|---|
| `Missing settings` | Run `python -m bootcamp setup` and paste the settings line again |
| `Azure rejected the key (error 401)` | The line was cut short when it was copied. Copy the whole line and run `python -m bootcamp setup` again |
| `No module named 'bootcamp'` in a notebook | The notebook is using the wrong Python. Click the kernel name at the top right of the notebook and choose **Python 3.12** (`/usr/local/bin/python`) in a Codespace, or **.venv** on your own computer |
| `No module named bootcamp` in the terminal, on your own computer | The terminal is not using the course's environment. Run `python3 install.py` (Windows: `py install.py`) |
| The Codespace says it has stopped | Click **Restart codespace**. Nothing is lost |
| A notebook or the README shows as a blank area, or you see `Error loading webview` | Your browser is blocking part of the editor. Open the Codespace in Chrome or Edge, in a normal window rather than a private or incognito one |

## Getting updates

New sessions, new projects and fixes are added to this page as the course goes on. Your Codespace, or the folder on your computer, does not change by itself. One command brings it up to date:

1. Open your Codespace from [github.com/codespaces](https://github.com/codespaces). On your own computer, open the course folder in VS Code and choose **Terminal → New Terminal**.
2. Click in the terminal at the bottom of the window, type this and press Enter:

   ```
   python -m bootcamp update
   ```

3. Run it again until it says `You already have everything that has been released.` When the course has renamed a folder, the first run brings the new folder and the second clears the old one.

The command downloads the current course from GitHub and compares it with yours, file by file:

| Your file | What happens |
|---|---|
| A file you do not have yet | It is added |
| A file you have not changed | It is brought up to date |
| A file you have changed, such as a notebook you ran or your project work | It is left exactly as it is. When the course has a newer version of it, the command says so and names the file |

To get the course's version of a file you have changed, rename yours first, for example `lesson.ipynb` to `my-lesson.ipynb`, and run the update again. You then have both.

Your settings in `.env` are not touched. The one folder that is always replaced is `bootcamp`, the course's own helper code.

You do not need **Sync fork** on GitHub or `git pull`. Sync fork changes your copy on GitHub and not your Codespace, and `git pull` stops when you have run a notebook that the course has since changed.

## The sessions

[SYLLABUS.md](SYLLABUS.md) has the dates and what each session covers.

| Session | You build |
|---|---|
| 1 | A summarizer that turns any long text into three bullet points, with a cost for every call |
| 2 | A function that triages fifty complaints, scored against their labels |
| 3 | `triage.py`: a script that survives bad answers and reports accuracy and cost |
| 4 | Your own Azure resource, and one task done by three different services |
| 5 | Three ways to read a document, compared on twenty invoices and receipts |
| 6 | A claims tracker with follow-up rules and a web app. Project 1 starts here |
| 7 | A scoreboard: Azure's Language service against the model on 200 messages |
| 8 | A feedback analyzer: themes, a brief with checked quotes, a dashboard |
| 9 | Experiments that show how a language model works, and a second model to compare |
| 10 | Six prompt techniques, each one measured on a development set and a test set |
| 11 | A chat app with memory, a system prompt and streaming |
| 12 | A guardrail: attacks on an assistant, four checks, and a before-and-after score |
| 13 | An extractor with checked quotes, and an assistant that uses a tool |

Each session folder holds:

| File | What it is |
|---|---|
| `deck.pptx` | The concept deck: the key ideas the notebook uses, in the order it uses them |
| `lesson.ipynb` | The notebook: runs top to bottom and ends with something that works |
| `data/` | The data the notebook reads. Session data is invented |
| `README.md` | One page: what you build, the key concepts, what you need |

Sessions 14 to 20 and Projects 2 and 3 arrive later in the course. When your instructor says they are out, run `python -m bootcamp update` in the terminal. It adds them and leaves your own work as it is: see [Getting updates](#getting-updates).

## The projects

| Project | You build | Starts in |
|---|---|---|
| `projects/project-1-claims-tracker-learner-version` | A claims tracker: twenty forms in, a tracker and a follow-up list out | Session 6 |

Each project has five parts. The first is five pieces for you to write. The others take what you built to a standard you can measure, add one more skill from earlier sessions, weigh the method and the cost, and end with your own material and a short demo. The brief is in the project's `README.md`, `report.txt` is where you write up what you found, and `check_project.py` tells you what is done in each part.

## Requests per minute

A new model deployment allows about ten requests a minute. Every notebook is written to stay near that: it sends ten items in one request and keeps answers it has already paid for. When you do reach the limit, the helper tells you it is waiting and then carries on.

Sessions 3, 5, 6, 7 and 8 each include one larger run, of twelve to fifty requests. The run happens the first time the notebook needs it, takes a few minutes, and saves its results in the session's `data` folder. After that the notebook reads the saved file.

## Layout

```
.devcontainer/    the Codespace definition
bootcamp/         the shared helper: from bootcamp import ask
sessions/01 … 13  one folder per session
projects/         one folder per project: the learner version is the one you work in
data/             the 2,000 invented complaints
```
