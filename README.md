<h1 align="center">ExamGuard</h1>

<p align="center">
  <strong>Check an exam paper against its syllabus, one question at a time.</strong><br>
  Runs locally on a CPU · No API key required · Works offline after setup
</p>

<p align="center">
  <a href="#interactive-video">Interactive video</a> ·
  <a href="#guided-demo">Screenshots</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#evaluation">Evaluation</a> ·
  <a href="docs/ExamGuard-review.csv">Sample CSV</a>
</p>

A lecturer reviewing a database exam finds a question on the Rabin Karp algorithm. Searching the syllabus finds the algorithm on page 28. There’s a catch. That page belongs to **Analysis of Algorithm**, a different course.

ExamGuard helps faculty spot cases like this before an exam goes out. It shows the matching course, passage and original PDF page for each supported question. A reviewer can then revise the wording, request a replacement or export the whole review.

## Interactive video

[![Watch the ExamGuard demo. The preview follows a DBMS answer to its source on page 36.](docs/demo/preview.webp)](https://github.com/bhanushaliparthhitesh/ExamGuard/raw/refs/heads/main/docs/demo/ExamGuard.mp4)

**[Watch or download the MP4](https://github.com/bhanushaliparthhitesh/ExamGuard/raw/refs/heads/main/docs/demo/ExamGuard.mp4)** · 53 seconds · On-screen captions · Model wait times shortened

**Try the interactive version.** [Download the project ZIP](https://github.com/bhanushaliparthhitesh/ExamGuard/archive/refs/heads/main.zip), extract it and open `docs/demo/index.html` in a browser. If you already cloned the repository, open that file directly. The player runs offline without Python or Ollama.

Jump to any of six chapters or leave **Pause for decisions** on to try two faculty review decisions. You can check your reasoning against the cited passage and download the sample CSV.

## Guided demo

Follow along with the [quick start](#quick-start) or inspect the screenshots below. The demo uses the archived [University of Mumbai R2012 Computer Engineering syllabus](https://www.sakec.ac.in/wp-content/uploads/2022/06/1.SE-CBGS-min.pdf) hosted by SAKEC. Its 44 pages contain 371 searchable passages. Use your institution’s current syllabus for an actual review.

### 1. Verify an answer against the PDF

![ExamGuard answers a DBMS question with Module 7 and shows the relevant passage from page 36.](docs/screenshots/answer.png)

In **Ask syllabus**, leave **All courses** selected and ask *Which module covers ACID properties in DBMS?* The answer points to **Module 7, Transactions Management and Concurrency**. Select **Page 36** to check the original table. The left column gives the module number and the right column gives the hours.

![Page 36 in the built-in viewer shows ACID properties in the row for Module 7.](docs/screenshots/source.png)

<details>
<summary><strong>Try a question the syllabus cannot verify</strong></summary>

Ask *Which MongoDB sharding keys are required?* The closest passage gives no support for a particular key. **Unverified** means the search found too little evidence to answer. A reviewer should check the document before ruling the topic out.

![The MongoDB question returns Unverified and labels the closest passage as insufficient evidence.](docs/screenshots/unverified.png)

</details>

### 2. Audit four questions together

Choose **Audit paper → Load sample paper**. The app selects **CEC404 · Database Management System** and fills in four questions. Press **Audit paper** below the editor.

![The sample DBMS paper in the audit screen with one topic match out of four questions and an Export CSV button.](docs/screenshots/audit.png)

| Sample question | Result | What to check |
| --- | --- | --- |
| Explain ACID properties. | **Topic match** | Page 36 lists ACID properties under transactions. Check the expected depth and marks. |
| Explain the Rabin Karp algorithm. | **Other course** | Page 28 lists the algorithm under CSC402. Confirm that it belongs on this paper. |
| Explain normalization and blockchain. | **Review** | Page 35 supports normalization. Check blockchain separately or split the question. |
| Explain MongoDB sharding. | **Unverified** | No passage met the evidence threshold. Check the syllabus manually or choose another topic. |

<details>
<summary><strong>See all four results and their source passages</strong></summary>

![The four review cards show a DBMS match, an algorithm from another course, partial support and an unverified question.](docs/screenshots/all-results.png)

</details>

### 3. Draft a replacement and export the review

Under question 4, enter **Normalization** as the replacement topic and select **Draft question**. ExamGuard checks the topic against the course, then asks the local model for a question and a supporting quotation.

![The MongoDB question remains visible above a draft about normalization and its quotation from page 35.](docs/screenshots/draft.png)

The draft asks for a definition. The syllabus asks students to *apply* normalization. If the goal is to test application, a lecturer could supply a table and ask students to normalize it to third normal form. **Faculty make the final decision on wording, difficulty and marks.**

Select **Export CSV** before changing tabs, editing the paper or switching settings. These actions clear the results. The [sample export](docs/ExamGuard-review.csv) shows how the original question, status, evidence and replacement stay together in one row.

<details>
<summary><strong>Explore the start screen, keyword search and mobile layout</strong></summary>

**Start screen** · Open another PDF or choose one of the three suggested questions.

![Desktop start screen with the sample syllabus, course selector and suggested questions.](docs/screenshots/home.png)

**Passage search** · Select **Keyword** and turn off **Use Qwen**. A search for graph traversals finds DFS and BFS on page 13 without generating an answer.

![Keyword search with Qwen switched off and the original Data Structures passages visible.](docs/screenshots/search.png)

**Narrow screen** · The course and retrieval controls sit above the editor at a width of 390 pixels.

<p align="center">
  <img src="docs/screenshots/mobile.png" width="320" alt="ExamGuard in a narrow browser window with the course and retrieval selectors above the question box.">
</p>

</details>

## Quick start

Install [Python 3.11 or 3.12](https://www.python.org/downloads/) with virtual environment support. For the full demo, install and open [Ollama](https://ollama.com/download). Keyword search and paper auditing also work without Ollama.

```bash
git clone https://github.com/bhanushaliparthhitesh/ExamGuard.git
cd ExamGuard
```

| Platform | Start the app |
| --- | --- |
| Windows | Double-click **Start-ExamGuard.bat** or run `py -3 start.py` |
| macOS or Linux | Run `python3 start.py` |

The launcher creates `.venv`, installs dependencies, downloads and verifies the sample PDF, and pulls missing models if Ollama is available. Allow roughly **1.1 GB** for both models, plus Python packages and Ollama. The first hybrid search builds the document index.

Open [127.0.0.1:8765](http://127.0.0.1:8765) if the browser does not open automatically. **Models ready** means both models are available. Keep the terminal open and press **Ctrl+C** to stop.

<details>
<summary><strong>Manual setup and troubleshooting</strong></summary>

Run these commands from the project directory with Ollama running. On macOS or Linux, replace `py -3` with `python3` and `.venv\Scripts\python.exe` with `.venv/bin/python`.

```powershell
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe setup_demo.py
ollama pull qwen2.5:1.5b
ollama pull all-minilm
ollama list
.venv\Scripts\python.exe app.py
```

- **Search only** means Qwen is unavailable. Check `ollama list`. If the service is stopped, run `ollama serve` in another terminal. Click the status badge to recheck.
- **Qwen ready** means the app can generate answers with keyword retrieval. Install `all-minilm` to enable hybrid search.
- **Sample unavailable** means you can still use **Open PDF**. If the publisher changed the file, keep the checksum check intact and load the new edition as a custom document.

</details>

## How it works

The app uses retrieval-augmented generation (RAG). It searches the PDF first and gives the language model up to three relevant passages. **The search engine assigns audit labels.** Qwen writes answers and drafts, so switching it off leaves the audit available.

| Stage | What happens | Code |
| --- | --- | --- |
| Read | PyMuPDF extracts text into passages that stay on one page. Each keeps its original page number. | [document.py](examguard/document.py) |
| Retrieve | BM25 ranks keyword matches. Hybrid search combines 55% normalized BM25 and 45% MiniLM similarity before course and phrase adjustments. | [engine.py](examguard/engine.py) |
| Check | Term coverage and ranking determine the audit label. A draft must include a quotation found in the selected passage. | [Review logic](examguard/engine.py) |
| Generate | Ollama runs Qwen2.5 1.5B for answers and drafts, and all-minilm for embeddings. | [local.py](examguard/local.py) |
| Review | FastAPI serves the HTML, CSS and JavaScript interface. The browser builds the CSV locally. | [app.py](app.py) · [Web client](web/app.js) |

See [design notes](docs/DESIGN.md) for matching thresholds, evidence checks and failure modes.

### Using your own material

- **Syllabus** · Choose **Open PDF** for an unlocked, searchable PDF up to 20 MB, 350 pages and 5,000 passages. Run OCR on scans first. Custom PDFs use whole-document search. Course filters and cross-course checks rely on the verified sample’s page map.
- **Exam paper** · Paste up to 30 questions, one per line, with at most 900 characters each. Include the context in each question because the app checks lines independently.
- **Privacy** · The server listens on loopback. All local tabs share one active document in memory. A new upload replaces it. Use trusted files, keep CSV exports private and avoid exposing the app on a public network.

## Evaluation

Both methods answered **18 of 25** practice questions correctly, including all five cases where the syllabus lacked the answer. Both missed six of the ten hard questions. The questions and grading were AI-assisted during development. This small run measures syllabus Q&A only. It does not establish how often the paper audit accepts an unsuitable question.

| Practice measure | [Keyword](evaluation/practice_run/bm25.csv) | [Hybrid](evaluation/practice_run/hybrid.csv) |
| --- | ---: | ---: |
| Correct overall | 18/25 (72%) | 18/25 (72%) |
| Easy / hard | 9/10 · 4/10 | 9/10 · 4/10 |
| Correctly declined absent questions | 5/5 | 5/5 |
| Responses with a fabricated fact or relationship | 2/25 | 1/25 |
| Mean time per query | 1.703 s | 1.200 s |
| Peak sampled process memory | 1,361.8 MiB | 1,469.2 MiB |

Keyword ran first on a Linux CPU. Cache state and answer length can affect timing. See [benchmark methodology and three failure examples](docs/RESULTS.md).

<details>
<summary><strong>Run the tests and reproduce the evaluation</strong></summary>

After setup, activate the environment in a second terminal. Use `.venv\Scripts\Activate.ps1` in Windows PowerShell or `source .venv/bin/activate` on macOS or Linux.

```bash
python -m unittest discover -s tests -v
python evaluate.py --summary evaluation/practice_run
```

Keep both Ollama models available to run the [practice questions](evaluation/practice.csv) again. Use a new output directory for each run.

```bash
python evaluate.py --input evaluation/practice.csv --out evaluation/repeat
```

Review both output CSVs against the cited pages. Set `correct` and `hallucinated` independently to `1` or `0`, record reasons in `notes`, then run the summary.

```bash
python evaluate.py --summary evaluation/repeat
```

For a fresh benchmark, fill [my_questions.csv](evaluation/my_questions.csv) with 10 easy, 10 hard and 5 absent questions. Supply expected answers and space-separated PDF page numbers. For absent questions, keep `UNVERIFIED` and leave pages blank. Freeze the questions before running `python evaluate.py --out evaluation/results`. Add `--pdf "path/to/file.pdf"` for another syllabus.

</details>

## Credits

Developed by [Parth Hitesh Bhanushali](https://github.com/bhanushaliparthhitesh). The archived [Heuristic NLP Curriculum Analyzer](https://github.com/Aravind-Sathesh/Heuristic-NLP-Based-Curriculum-Analyzer) informed the problem analysis. ExamGuard was implemented independently. ChatGPT/Codex assisted with design, implementation, testing, the practice benchmark and documentation.

The sample PDF and model weights download separately. See [Qwen2.5 1.5B](https://ollama.com/library/qwen2.5:1.5b), [all-minilm](https://ollama.com/library/all-minilm), [PyMuPDF](https://pymupdf.readthedocs.io/) and the [other dependencies](requirements.txt) for their respective licences.
