# How the review works

## A question from start to finish

Consider a lecturer asking which DBMS module includes ACID properties. The app identifies DBMS as the scope for the sample document. It searches for the specific terms inside that course. This prevents generic descriptions of database systems from crowding out the actual teaching content. On the sample, the relevant row begins with 7 on PDF page 36. The app passes the text to Qwen and attaches the original passage and page reference itself.

| File | Responsibility |
| --- | --- |
| start.py and setup_demo.py | Prepare local dependencies, the public sample and both model files |
| app.py | Serve the local interface, replace the active PDF and render cited pages |
| examguard/document.py | Extract PDF text, retain physical page numbers and label the known sample |
| examguard/engine.py | Rank passages, check evidence, audit topics and request replacement drafts |
| examguard/local.py | Call the local Ollama service using JSON over loopback |
| web/ | Browser interface, page viewer and CSV export, with no external assets |
| evaluate.py | Run the paired experiment, sample process memory and summarize reviewed CSVs |
| tests/test_engine.py | Exercise parsing, evidence, abstention and course matching |

## Retrieval

PyMuPDF extracts text blocks in PDF source order. Long blocks use windows of 110 words with 20 words of overlap. Windows stay on one page to preserve citations. We keep case in displayed evidence and normalize whitespace. PDF tables can still be ambiguous, so the page viewer renders the original.

Keyword retrieval uses BM25 with k1 of 1.5 and b of 0.75. It favours rare terms and accounts for passage length. Hybrid retrieval combines 55% normalized BM25 with 45% nonnegative cosine similarity from local MiniLM vectors. Both methods add identical course and adjacent-word bonuses. The ranking numbers are heuristics, never probabilities. The embedding matrix lives in memory and is built once per document on first use.

For Q&A the top four results are checked for overlap with the question. If none cover 26% of its filtered terms or the highest rank is below 0.17, ExamGuard abstains. Otherwise it sends up to three passages to Qwen with temperature zero. It rejects unknown responses, some unsupported numeric claims and answers that lack basic evidence overlap. The source cards show context supplied to the model. They do not prove each generated claim. A document may mention a concept without teaching its definition.

## Reviewing a paper

For each question, the engine chooses the best passage using rank and term coverage. A topic match needs coverage of at least 0.68 and rank of at least 0.49. A stronger supported match in a different sample course can trigger Other course. Partial evidence with coverage of at least 0.30 and rank of at least 0.19 triggers Review. Other cases are Unverified. These provisional cutoffs need validation with faculty. An unverified result cannot establish that an item is out of syllabus.

The instructor supplies a new focus for a replacement draft. The topic must match first. Qwen returns a question and quotation. The engine checks that the quote occurs in the selected passage and that the quote and question share terms with the chosen focus. A human still needs to verify relevance, correctness, difficulty and marks. The original question is retained alongside the draft in the export.

## Scope decisions

FastAPI and a small HTML/CSS/JavaScript client provide a local interface without frontend build tools. Ollama runs both models, avoiding an additional PyTorch installation. The app intentionally uses one uploaded document at a time. There is no hosted inference, user account, external vector database, training job or online analytics. The course map is specific to the sample checksum. Automatic course detection in arbitrary documents is future work.
