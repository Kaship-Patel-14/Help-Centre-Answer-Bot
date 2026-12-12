"""Load original Hearth sources. Each short article is one retrieval unit."""
from dataclasses import dataclass
from datetime import date
from hashlib import sha256
from pathlib import Path
import json
import re

import pandas as pd

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "data" / "source"
REVIEW = ROOT / "data" / "reviewed-hashes.json"
ARTICLE = re.compile(r"# ([^\n]+)\n\s*Article: (A\d\d)\nLast updated: (\d{4}-\d{2}-\d{2})\s*\n(.+)", re.S)

@dataclass(frozen=True)
class Article:
    id: str
    title: str
    updated: str
    body: str
    hash: str

    @property
    def text(self):
        return self.title + "\n\n" + self.body

    @property
    def lines(self):
        return [line.strip() for line in self.body.splitlines() if line.strip()]


def load_articles(source=SOURCE):
    directory = source / "articles"
    articles = {}
    expected = {f"A{i:02}" for i in range(1, 41)}
    for path in sorted(directory.iterdir()):
        if not path.is_file() or path.suffix != ".md":
            raise ValueError(f"Unexpected article entry: {path}")
        raw = path.read_bytes()
        match = ARTICLE.fullmatch(raw.decode("utf-8").replace("\r\n", "\n").strip())
        if not match:
            raise ValueError(f"Malformed article: {path.name}")
        title, aid, updated, body = match.groups()
        date.fromisoformat(updated)
        if aid != path.stem or aid in articles or not body.strip():
            raise ValueError(f"Invalid ID or empty body in {path.name}")
        articles[aid] = Article(aid, title, updated, body.strip(), sha256(raw).hexdigest())
    if set(articles) != expected:
        raise ValueError(f"Article ID differences: {sorted(expected ^ set(articles))}")
    return articles


def load_questions(source=SOURCE):
    frame = pd.read_csv(source / "questions.csv", dtype=str, keep_default_na=False)
    if list(frame.columns) != ["id", "question"]:
        raise ValueError("Expected exactly id,question")
    texts = frame.question.str.strip().str.casefold()
    if len(frame) != 60 or set(frame.id) != {f"Q{i:02}" for i in range(1, 61)}:
        raise ValueError("Expected one row for each ID Q01 through Q60")
    if texts.eq("").any() or texts.duplicated().any():
        raise ValueError("Empty or duplicate question text")
    return frame


def check_review(articles):
    expected = json.loads(REVIEW.read_text(encoding="utf-8"))
    current = {aid: a.hash for aid, a in articles.items()}
    if current != expected:
        raise ValueError("The corpus differs from the policy review. Review changed articles and update the register before serving answers.")
