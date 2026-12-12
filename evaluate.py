"""Audit a completed run against transparent project-authored labels."""
import argparse
from pathlib import Path
import json

import pandas as pd
from kb import ROOT, load_articles, load_questions
from bot import ANSWERED

def evaluate(run):
    rubric = pd.read_csv(ROOT / "reports/review-rubric.csv", keep_default_na=False).set_index("id")
    output = pd.read_csv(run / "answers.csv", keep_default_na=False)
    source = load_questions()
    assert list(output.columns) == ["id", "answer", "article_ids"]
    assert output.id.tolist() == source.id.tolist() and output.answer.str.strip().ne("").all()
    traces = json.loads((run / "trace.json").read_text(encoding="utf-8"))
    assert [t["id"] for t in traces] == output.id.tolist()
    articles = load_articles()
    audit = []
    for t, row in zip(traces, output.itertuples(index=False), strict=True):
        gold = rubric.loc[row.id]
        expected_ids = set(filter(None, gold.required_sources.split(";")))
        actual_ids = set(filter(None, row.article_ids.split(";")))
        ranked = [a for a, _ in t["ranked"]]
        assert row.answer == t["answer"] and t["question"] == source.loc[source.id == row.id,"question"].iat[0]
        assert row.article_ids == ";".join(t["ids"])
        audit.append({"id":row.id, "expected":gold.expected_status, "observed":t["status"],
                      "status_match":t["status"]==gold.expected_status,
                      "required_sources":gold.required_sources, "cited":row.article_ids,
                      "cites_required":expected_ids <= actual_ids,
                      "valid_citations":actual_ids <= set(articles) and len(t["ids"])==len(actual_ids),
                      "retrieved_all_at_8":expected_ids <= set(ranked),
                      "retrieved_any_at_8":bool(expected_ids.intersection(ranked)),
                      "retrieved_at_1":ranked[0] in expected_ids, "targeted":bool(expected_ids),
                      "required_multi":len(expected_ids)>1, "cited_multi":len(actual_ids)>1})
    frame = pd.DataFrame(audit)
    tagged = frame[frame.targeted]
    abstain = frame[~frame.expected.isin(ANSWERED)]
    result = {"rows":len(frame), "matching_status":int(frame.status_match.sum()),
              "required_citations_present":int(frame.cites_required.sum()),
              "rows_with_invalid_ids":int((~frame.valid_citations).sum()),
              "targeted_questions":len(tagged), "hit_at_1":int(tagged.retrieved_at_1.sum()),
              "any_at_8":int(tagged.retrieved_any_at_8.sum()), "all_at_8":int(tagged.retrieved_all_at_8.sum()),
              "required_multiple_sources":int(frame.required_multi.sum()), "multiple_sources_cited":int(frame.cited_multi.sum()),
              "expected_abstentions":len(abstain),
              "correct_abstentions":int((~abstain.observed.isin(ANSWERED)).sum()),
              "missing_from_raw_top_8":tagged.loc[~tagged.retrieved_all_at_8, "id"].tolist()}
    frame.to_csv(run / "question-audit.csv", index=False)
    (run / "metrics.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    evaluate(parser.parse_args().run)
