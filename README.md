# ExamGuard

A local syllabus assistant for faculty reviewing a draft question paper. Ask about the curriculum, inspect the original page, review a batch of questions and suggest a replacement for a flagged item.

## Run on Windows

1. Extract the ZIP into a writable folder. Install [64-bit Python 3.12](https://www.python.org/downloads/) with the Python launcher and [Ollama](https://ollama.com/download). Open Ollama once.
2. Double-click **Start-ExamGuard.bat** or run `py -3 start.py` from the extracted folder.
3. The browser opens at [127.0.0.1:8765](http://127.0.0.1:8765). Wait for **Models ready**. Keep the terminal open. Press Ctrl+C to stop.

On macOS or Linux install Python with venv support and Ollama, then run `python3 start.py`. Use Python 3.11 or 3.12 for the simplest setup.

The first launch creates a virtual environment, installs five direct dependencies, downloads the sample PDF and pulls any missing models. Allow about 1.1 GB for the model downloads plus Python packages and Ollama itself. Setup time depends on network speed. Prepare before the demonstration. A CPU works. No API keys are required. Subsequent launches work offline with the files and models in place.

## A quick demonstration

1. Select **All courses** and ask **Which module covers ACID properties in DBMS?** Check Module 7 against page 36. Click the page number to inspect the scan of the original layout.
2. Ask **Which MongoDB sharding keys are required?** Look for an unverified result.
3. Open **Audit paper** and select **Load sample paper**. The example chooses Database Management System. Click **Audit paper** below the text box. Review the matches for ACID, Rabin Karp, a mixed question and MongoDB. Use one question per line for your own paper.
4. For the MongoDB question, enter **ACID properties** as the replacement topic. Click **Draft question**. Check the quotation, then export the review CSV. Drafts are suggestions for a person to approve.
5. Switch between **Keyword** and **Hybrid** to inspect retrieval. Turning off Qwen lets you inspect matching passages alone. If the app says **Search only**, AI answers and drafts are unavailable.

## Source and scope

The demonstration uses one public [University of Mumbai Computer Engineering syllabus hosted by SAKEC](https://www.sakec.ac.in/wp-content/uploads/2022/06/1.SE-CBGS-min.pdf). This is the archived R2012 second-year edition, 44 physical PDF pages. It is not a current examination notice. The setup script verifies the exact file and stores it locally under `data/mumbai.pdf`. The PDF is downloaded from the publisher separately from the code.

Open a different searchable PDF using **Open PDF**. Limit 20 MB, 350 pages and 5,000 passages. Course filters and cross-course checks use a manually checked page map for the exact sample. Other PDFs use whole-document search. Scans need prior OCR. The question paper input accepts pasted text, up to 30 lines of 900 characters each. Questions are independent. Include relevant context each time.

## Manual setup and troubleshooting

If the launcher cannot find Ollama, reopen the terminal after installation. Run the following commands from the project folder with the Ollama service running. Use `ollama serve` in a separate terminal only if the service is stopped.

```powershell
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe setup_demo.py
ollama pull qwen2.5:1.5b
ollama pull all-minilm
ollama list
.venv\Scripts\python.exe app.py
```

For macOS/Linux replace `py -3` with `python3` and `.venv\Scripts\python.exe` with `.venv/bin/python`. If the sample host is unavailable, use the source link and save the exact file as `data/mumbai.pdf`, or use Open PDF. If the host returns a different edition, leave the checksum intact and use Open PDF. When the models finish downloading, click the status badge to recheck them. On limited hardware choose Keyword and keep Qwen enabled. The first hybrid request builds the index and can take longer.

## Measure the system

The practice set was generated with AI during development. Use your own questions for the internship requirement. Fill `evaluation/my_questions.csv` with 10 easy, 10 hard and 5 absent questions. Include expected answers and space-separated physical page numbers. For absent questions keep UNVERIFIED and leave pages blank. Freeze the set before both runs.

With the launcher open, use a second terminal in the project directory.

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe evaluate.py --out evaluation/results
```

Each method produces a CSV. Review all responses and citations. Fill the correct and hallucinated columns with 1 or 0 and record reasons for errors. The report deliberately leaves accuracy pending until grading is complete. Use a new output folder for every run. Avoid other Ollama workloads while measuring memory.

```powershell
.venv\Scripts\python.exe evaluate.py --summary evaluation/results
```

To repeat the example benchmark, pass `--input evaluation/practice.csv --out evaluation/repeat` to evaluate.py. To evaluate a different document, add `--pdf "path/to/file.pdf"` and prepare matching questions. See [development results](docs/RESULTS.md) and [technical notes](docs/DESIGN.md).

## Privacy and use

The app listens on loopback and uses a single in-memory document shared by its local tabs. Uploaded PDFs are not intentionally saved by the app. New uploads replace the active document. Downloads, terminal history, model software and other local programs can retain data. Keep exported CSVs private and use public examples in a demo. Do not expose this single-user prototype on a public interface. Use trusted documents. Model output can be wrong even when the page is relevant.

## Credits and disclosure

The archived [Heuristic NLP Curriculum Analyzer](https://github.com/Aravind-Sathesh/Heuristic-NLP-Based-Curriculum-Analyzer) informed the problem analysis. This implementation was written independently. The ZIP contains no source files or weights from that repository. The models are [Qwen2.5 1.5B](https://ollama.com/library/qwen2.5:1.5b) and [all-minilm](https://ollama.com/library/all-minilm). See [PyMuPDF](https://pymupdf.readthedocs.io/) and the other dependencies for their respective licences.

ChatGPT/Codex helped design, implement and test this prototype and create the practice benchmark. Review the code and disclose assistance when submitting. The personal evaluation, market research, personal time record and recorded pitch are separate from this software package.
