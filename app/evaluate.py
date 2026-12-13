import csv
import io
import json
import sys
import time
from pathlib import Path
from rag_pipeline import answer_question, FALLBACK

CONFIGS = {"1": {"size": 500, "top_k": 3}, "2": {"size": 1000, "top_k": 5}}
QUESTIONS = Path("data/evaluation_questions.json")
OUT = Path("outputs/evaluation_results")
FIELDS = ["id", "type", "question", "expected", "generated", "sources_cited",
          "retrieval_hit", "citation_ok", "refused", "correct", "seconds"]


def matches(chunk, document, pages):
    return chunk["document"] == document and chunk["page"] in pages


def yes_no(value):
    return "yes" if value else "no"


def read_rows(path):
    if not path.exists():
        return []
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1252", errors="replace")
    first_line = text.splitlines()[0] if text else ""
    delimiter = max([",", ";", "\t"], key=first_line.count)
    reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)
    rows = []
    for row in reader:
        rows.append({(k or "").strip(): (v or "") for k, v in row.items()})
    return rows

def write_rows(path, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

def run(config_id):
    cfg = CONFIGS[config_id]
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"config{config_id}.csv"
    rows = read_rows(path)
    done = {int(r["id"]) for r in rows}

    for q in json.loads(QUESTIONS.read_text(encoding="utf-8")):
        if q["id"] in done:
            continue
        print(f"[config {config_id}] question {q['id']}/20: {q['question']}")
        start = time.time()
        result = answer_question(q["question"], size=cfg["size"], top_k=cfg["top_k"])
        seconds = round(time.time() - start)

        answerable = q["document"] is not None
        refused = result["answer"] == FALLBACK
        row = {
            "id": q["id"], "type": q["type"], "question": q["question"],
            "expected": q["expected"], "generated": result["answer"],
            "sources_cited": "; ".join(f"{s['document']} p{s['page']}" for s in result["sources"]) if result["cited"] else "",
            "retrieval_hit": "", "citation_ok": "", "refused": yes_no(refused),
            "correct": "", "seconds": seconds,
        }
        if answerable:
            row["retrieval_hit"] = yes_no(any(matches(c, q["document"], q["pages"]) for c in result["retrieved"]))
            if result["cited"]:
                row["citation_ok"] = yes_no(any(matches(s, q["document"], q["pages"]) for s in result["sources"]))
        else:
            row["correct"] = yes_no(refused)   # a refusal is the right answer here
        rows.append(row)
        write_rows(path, rows)                 # saved after every question

    print(f"Done. Open {path} and fill the 'correct' column (yes/no) for answerable questions.")


def score():
    for config_id, cfg in CONFIGS.items():
        rows = read_rows(OUT / f"config{config_id}.csv")
        if not rows:
            print(f"Config {config_id}: no results yet")
            continue
        answerable = [r for r in rows if r["type"] != "unanswerable"]
        unanswerable = [r for r in rows if r["type"] == "unanswerable"]
        blank = [r["id"] for r in answerable if not r["correct"].strip()]
        if blank:
            print(f"Config {config_id}: fill the 'correct' column for question ids {blank}")
        correct = sum(r["correct"].strip().lower() == "yes" for r in rows)
        checked = [r for r in answerable if r["citation_ok"] in ("yes", "no")]
        hits = [r for r in answerable if r["retrieval_hit"] == "yes"]
        refusals = [r for r in unanswerable if r["refused"] == "yes"]
        print(f"\nConfig {config_id}: chunk size {cfg['size']}, Top-{cfg['top_k']}")
        print(f"  Answer correctness: {correct}/{len(rows)}")
        print(f"  Citation correctness: {sum(r['citation_ok'] == 'yes' for r in checked)}/{len(checked)}")
        print(f"  Unanswerable handling: {len(refusals)}/{len(unanswerable)}")
        print(f"  Retrieval hit rate: {len(hits)}/{len(answerable)}")


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg in CONFIGS:
        run(arg)
    elif arg == "score":
        score()
    else:
        print("Usage: python app\\evaluate.py 1   |   2   |   score")