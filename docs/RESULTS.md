# Development benchmark

These are practice results from a Linux CPU workspace using Python 3.12, PyMuPDF 1.26.6, Qwen2.5 1.5B and all-minilm on the archived 44-page University of Mumbai syllabus. The questions and grading were AI-assisted. They were used during development, so these numbers are exploratory. They are not an independent test or measurements from the applicant's laptop.

| Measure | Keyword | Hybrid |
| --- | ---: | ---: |
| Correct overall | 18/25 (72%) | 18/25 (72%) |
| Easy | 9/10 | 9/10 |
| Hard | 4/10 | 4/10 |
| Correct abstentions on absent questions | 5/5 | 5/5 |
| Responses with a fabricated fact or relationship | 2/25 (8%) | 1/25 (4%) |
| Mean seconds per query | 1.703 | 1.200 |
| Highest sampled combined process RSS | 1,361.8 MiB | 1,469.2 MiB |

Both approaches passed the same 18 questions. The hybrid run used about 107 MiB more sampled RAM. One paired run, always keyword first, cannot establish a speed advantage. Answer length, machine load and cache state can affect timing. Both runs missed six hard questions.

## Method

Both passes used [the same 25 prompts](../evaluation/practice.csv), the same evidence checks, model, seed and generation prompt. The retrieval method was the only intentional change. Time was measured around the complete ask call after model warm-up and document indexing. It includes fast abstentions, question embedding where applicable, retrieval and any answer generation. The first interactive query can take longer. RSS was sampled approximately every 0.2 seconds for Python and visible Ollama and llama-server processes. RSS can double-count shared pages and miss brief peaks. It excludes the browser and separate GPU memory.

An answer earns 1 only if it includes all requested items with a supporting page, or appropriately declines an absent question. A correct page alone earns no credit. Hallucination is graded separately as an invented fact or unsupported factual relationship. An omission, an irrelevant list of real items, an ignored filter or an unnecessary refusal is graded incorrect without automatically counting as hallucination. The two cases counted were mislabelling derivations as normal forms in both runs and classifying an optimal binary search tree as a shortest-path variant in the keyword run. This involves judgement. Review the individual CSVs before comparing scores.

The [keyword results](../evaluation/practice_run/bm25.csv) and [hybrid results](../evaluation/practice_run/hybrid.csv) retain responses, grades, timings and page references. Full passages are omitted from the distributed example sheets. Your own local runs include them for verification.

## Three failures worth fixing

1. **Q13, page 39.** The model chose leftmost and rightmost derivations instead of CNF and GNF. The correct page includes several adjacent topics. Preserve the hierarchy between headings and bullets and require a quoted phrase supporting the specific relationship.
2. **Q19, page 28.** Both answers missed the all-pairs shortest-path variant. The keyword run also returned an unrelated tree algorithm. Parse lists into individual items and check the requested count before presenting the answer.
3. **Q20, page 28.** The model returned problem names instead of the two methods, dynamic programming and branch and bound. Retrieve matching headings separately and compare the evidence from both before generating a response.

Before using the tool to approve a paper, collect examples of borderline questions from faculty and measure false approvals. Keep the source viewer and the human approval step.
