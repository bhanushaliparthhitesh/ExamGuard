"""Run the identical questions against two retrieval methods. No automatic grading of truth."""

import argparse, csv, json, time, threading, statistics, sys
from pathlib import Path
import psutil
from examguard.engine import Engine
from examguard.document import DEMO
from examguard import local

ROOT = Path(__file__).resolve().parent
EVAL = ROOT / "evaluation"


def memory():
    total = 0
    for proc in psutil.process_iter(["name", "memory_info", "pid"]):
        try:
            if proc.pid == psutil.Process().pid or (proc.info["name"] or "").lower().startswith(
                ("ollama", "llama-server")
            ):
                total += proc.info["memory_info"].rss
        except (psutil.Error, AttributeError):
            continue
    return total / 1048576


def run(args):
    with args.input.open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if (
        any(not r["question"].strip() or not r["expected"].strip() for r in rows)
        or any(
            sum(r["category"] == k for r in rows) != n
            for k, n in [("easy", 10), ("hard", 10), ("absent", 5)]
        )
        or len(rows) != 25
    ):
        sys.exit("Fill 10 easy, 10 hard and 5 absent questions and expected answers first.")
    e = Engine(args.pdf.read_bytes(), args.pdf.name)
    if not all(local.status().values()):
        sys.exit("Start Ollama with qwen2.5:1.5b and all-minilm installed.")
    args.out.mkdir(exist_ok=False, parents=True)
    for mode in ["bm25", "hybrid"]:
        if mode == "hybrid":
            e.prepare()
        # Warm up the same chat model before starting each timed pass.
        local.generate(
            "Return OK in the answer field.",
            {},
            {
                "type": "object",
                "properties": {"answer": {"type": "string"}},
                "required": ["answer"],
            },
        )
        with (args.out / (mode + ".csv")).open("w", encoding="utf-8-sig", newline="") as f:
            writer = None
            for num, r in enumerate(rows, 1):
                stop = threading.Event()
                samples = [memory()]

                def watch():
                    while not stop.wait(0.2):
                        samples.append(memory())

                thread = threading.Thread(target=watch, daemon=True)
                thread.start()
                start = time.perf_counter()
                try:
                    answer = e.ask(r["question"], mode)
                    elapsed = time.perf_counter() - start
                finally:
                    stop.set()
                    thread.join()
                hit_pages = {h["page"] for h in answer["sources"]}
                expected = {int(i) for i in r["pages"].split() if i.isdigit()}
                result = dict(
                    **r,
                    method=mode,
                    model=answer["model"],
                    response=answer["answer"],
                    status=answer["status"],
                    cited_pages=" ".join(map(str, sorted(hit_pages))),
                    page_hit=int(bool(expected & hit_pages)) if expected else "",
                    passages=json.dumps([s["text"] for s in answer["sources"]], ensure_ascii=False),
                    seconds=round(elapsed, 3),
                    peak_sampled_rss_mib=round(max(samples + [memory()]), 1),
                    correct="",
                    hallucinated="",
                    notes="",
                )
                if writer is None:
                    writer = csv.DictWriter(f, fieldnames=list(result))
                    writer.writeheader()
                writer.writerow(result)
                f.flush()
                print(mode, num, result["seconds"], result["response"][:90], flush=True)
    summary(args.out)


def summary(folder):
    for file in [folder / "bm25.csv", folder / "hybrid.csv"]:
        with file.open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        if len(rows) != 25:
            sys.exit("Incomplete run. Expected 25 responses per file.")
        print(
            file.stem,
            "mean seconds",
            round(statistics.mean(float(r["seconds"]) for r in rows), 3),
            "peak sampled RSS MiB",
            max(float(r["peak_sampled_rss_mib"]) for r in rows),
        )
        for field in ["correct", "hallucinated"]:
            grades = [int(r[field]) for r in rows if r[field] in ("0", "1")]
            print(
                field,
                (
                    f"{sum(grades)}/25 ({sum(grades)*4}%)"
                    if len(grades) == 25
                    else "pending human grading"
                ),
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--input", type=Path, default=EVAL / "my_questions.csv")
    p.add_argument("--pdf", type=Path, default=DEMO)
    p.add_argument("--out", type=Path, default=EVAL / "results")
    p.add_argument("--summary", type=Path)
    args = p.parse_args()
    summary(args.summary) if args.summary else run(args)
