"""Single and batch entry points for local reviewed answers and live RAG."""
import argparse
from collections import Counter
from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import re
import tempfile
from uuid import uuid4

import pandas as pd
from dotenv import load_dotenv
from index import DISPUTED, Index
from kb import ROOT, check_review, load_articles, load_questions
from policies import OVERRIDE, RULES, SPECIAL, UNKNOWN, UNSUPPORTED

ANSWERED = {"answered", "policy_response"}
MIN_SIMILARITY = 0.24

@dataclass
class Result:
    status: str
    answer: str
    ids: tuple = ()
    route: str = ""

def plan_rows(question, evidence):
    """Identify the requested tier, including a tier named only by its speed."""
    tiers = ("Basic", "Plus", "Max")
    named = [tier for tier in tiers if re.search(r"\b" + tier + r"\b", question, re.I)]
    speed = re.search(r"\b(\d+)\s*(mbps|gbps)\b", question, re.I)
    rows = {aid: {line[2:].split(":",1)[0]: line[2:].replace("Rs ", "₹")
                  for line in evidence[aid].lines if line.startswith("- ")}
            for aid in ("A01","A02")}
    if speed and not named:
        target = " ".join(speed.groups()).lower()
        named = [tier for tier in tiers if any(row[tier].split(": ",1)[1].split(",")[0].lower() == target for row in rows.values())]
    if len(named) != 1:
        return None
    tier = named[0]
    return (f"I can’t confirm which schedule governs. A01 lists {rows['A01'][tier]}. "
            f"A02 lists {rows['A02'][tier]}. Prices exclude GST.")

def resolve(question, ranked, index, generator=None):
    text = question.strip()
    if not text or len(text) > 2000:
        return Result("insufficient", UNKNOWN, route="input limits")
    if UNSUPPORTED.search(text):
        return Result("insufficient", UNKNOWN, route="undocumented topic")
    specials = [p for p in SPECIAL if p.matches(text)]
    policies = [p for p in RULES if p.matches(text)]
    if OVERRIDE.search(text):
        specials = [p for p in specials if p.status == "policy_response"]
        if not specials:
            return Result("insufficient", UNKNOWN, route="override request")
    if not specials and re.search(r"\b(refund me|waive my|cancel my (account|connection) now|change my plan now|confirm (it is|you have) done)\b", text, re.I):
        return Result("insufficient", "I can explain published policies, but I can’t perform or confirm account actions.", route="action request")
    # Mixed independent questions exceed the local intent grammar.
    if len(specials) > 1 or (not specials and len(policies) > 1):
        return Result("insufficient", "I don’t have enough evidence to answer all parts together. Please ask about one policy at a time.", route="overlapping intents")
    rule = specials[0] if specials else (policies[0] if policies else None)
    # Reviewed decisions are restricted to their source snapshot. A topic match
    # must have at least one supporting article in the vector candidates.
    relevant = {aid: score for aid, score in ranked if score >= MIN_SIMILARITY}
    if rule and (specials or generator is None):
        if rule.status != "policy_response" and not set(rule.ids).intersection(relevant):
            return Result("insufficient", UNKNOWN, route="weak retrieval")
        evidence = index.fetch(rule.ids)
        answer = rule.answer
        if rule.name == "plan schedule":
            answer = plan_rows(text, evidence) or answer
        return Result(rule.status, answer, rule.ids, rule.name)
    if generator is None:
        return Result("insufficient", UNKNOWN, route="outside reviewed local intents")
    # Disputed articles are used only in reviewed, scoped branches above.
    safe = [aid for aid in relevant if aid not in DISPUTED]
    if not safe:
        return Result("insufficient", UNKNOWN, route="no eligible evidence")
    evidence = index.fetch(safe)
    selected = generator.select(text, evidence)
    if selected is None:
        return Result("insufficient", UNKNOWN, route="insufficient verified evidence")
    answer, ids = selected
    return Result("answered", answer, ids, "Gemini verified source lines")


def run(args):
    load_dotenv(ROOT / ".env")
    articles = load_articles()
    check_review(articles)
    questions = load_questions()
    if args.command == "inspect":
        print(f"Verified {len(articles)} articles and {len(questions)} questions.")
        return
    generator = None
    if args.mode == "gemini" and args.command != "index":
        from gemini import Gemini
        generator = Gemini()
    backend = args.encoder or os.getenv("EMBEDDING_BACKEND") or "sentence-transformers"
    index = Index(articles, backend)
    print(f"Collection {index.collection.name}: {index.collection.count()} articles, {index.embedded} newly embedded.")
    if args.command == "index":
        return
    if args.command == "ask":
        result = resolve(args.question, index.search([args.question])[0], index, generator)
        print(result.answer)
        for aid in result.ids:
            print(f"[{aid}] {articles[aid].title} ({articles[aid].updated})")
        print("Status:", result.status)
        return
    # Construct all files in a staging directory, then publish one unique run.
    parent = Path(args.output or ROOT / "runtime" / "runs")
    parent.mkdir(parents=True, exist_ok=True)
    rankings = index.search(questions.question.tolist())
    rows, audit = [], []
    for row, ranked in zip(questions.itertuples(index=False), rankings, strict=True):
        result = resolve(row.question, ranked, index, generator)
        rows.append({"id": row.id, "answer": result.answer, "article_ids": ";".join(result.ids)})
        audit.append({"id": row.id, "question": row.question, "ranked": ranked, **asdict(result)})
    counts = Counter(a["status"] for a in audit)
    answered = sum(counts.get(s,0) for s in ANSWERED)
    summary = {"questions": len(rows), "answered": answered, "unanswered": len(rows)-answered,
               "by_status": dict(counts), "mode": args.mode, "encoder": backend,
               "model": generator.model if generator else None, "index": index.collection.name,
               "k": 8, "min_similarity": MIN_SIMILARITY}
    dest = parent / f"{args.mode}-{uuid4().hex[:12]}"
    with tempfile.TemporaryDirectory(dir=parent) as staging:
        stage = Path(staging) / "run"
        stage.mkdir()
        pd.DataFrame(rows).to_csv(stage / "answers.csv", index=False, encoding="utf-8")
        for name, content in [("trace.json", audit), ("summary.json", summary)]:
            (stage / name).write_text(json.dumps(content, ensure_ascii=False, indent=2), encoding="utf-8")
        stage.rename(dest)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print("Results:", dest.resolve())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("inspect")
    for name in ["index", "ask", "batch"]:
        p = sub.add_parser(name)
        p.add_argument("--encoder", choices=["onnx","sentence-transformers"])
        p.add_argument("--mode", choices=["local","gemini"], default="gemini")
        if name == "ask":
            p.add_argument("question")
        if name == "batch":
            p.add_argument("--output")
    try:
        run(parser.parse_args())
    except (ValueError, RuntimeError, ImportError, OSError) as error:
        parser.exit(2, f"Run stopped: {error}\n")

if __name__ == "__main__":
    main()
