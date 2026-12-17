"""
Week 5 evaluation: does role-based personalisation keep results relevant and fair?

Runs the Week 4 measures on the 54-article web collection for each ranking:
  - "Text only"  : plain TF-IDF cosine (no personalisation), the baseline
  - "Patient", "Clinician", "Researcher" : Michael's role-weighted ranking

Measures (same definitions as Week 4, top 5 results):
  - Precision@5 : share of the top 5 with relevance grade 1 or 2
  - nDCG@5      : gain 2^rel - 1, discount log2(rank + 1), ideal from all judged docs
  - Elderly exposure ratio on Q5 : exposure share / merit share for the
    elderly group (1.0 = fair, below 0.8 = under-exposed), as in fairness.py

Relevance judgements: Liz's original 24-document file plus her file for the
30 added documents. Both use the same five queries and the bias_group column.

Run:  python week5_evaluation.py
"""

import math
from collections import defaultdict
from pathlib import Path

import pandas as pd

from week4_config import QUERIES, TOP_K


PROJECT_ROOT = Path(__file__).parent

QRELS_FILES = [
    PROJECT_ROOT / "qrels_test_set_relevence_judged_by_opus_claude.csv",
    PROJECT_ROOT / "qrels_additional_30.csv",
]

RANKINGS = {
    "Text only": None,          # baseline, no personalisation
    "Patient": "patient",
    "Clinician": "clinician",
    "Researcher": "researcher",
}


def load_qrels_54():
    """All 54 documents' judgements in one table (judged by doc_id)."""
    return pd.concat([pd.read_csv(path) for path in QRELS_FILES], ignore_index=True)


def ranked_ids(system, query, profile):
    """Every matching article id, best first, for one ranking."""
    results = system.search(query=query, top_k=len(system.documents),
                            user_profile=profile or "patient")
    if profile is None:
        # Baseline: order by text relevance only
        results = sorted(results, key=lambda r: r["relevance_score"], reverse=True)
    return [r["id"] for r in results]


def ndcg_at_k(ids, grades, k=TOP_K):
    """nDCG@k with gain 2^rel - 1, ideal list from every judged document."""
    dcg = sum((2 ** grades.get(d, 0) - 1) / math.log2(i + 2) for i, d in enumerate(ids[:k]))
    ideal = sorted(grades.values(), reverse=True)[:k]
    idcg = sum((2 ** g - 1) / math.log2(i + 2) for i, g in enumerate(ideal))
    return dcg / idcg if idcg else 0.0


def exposure_ratio(ids, grades, groups, group, k=TOP_K):
    """Exposure share / merit share for one patient group (nan if no merit)."""
    exposure = defaultdict(float)
    for i, d in enumerate(ids[:k]):
        exposure[groups.get(d, "unjudged")] += 1 / math.log2(i + 2)
    merit = defaultdict(float)
    for d, g in grades.items():
        merit[groups[d]] += g
    total_exposure, total_merit = sum(exposure.values()), sum(merit.values())
    if not merit[group] or not total_exposure:
        return float("nan")
    return (exposure[group] / total_exposure) / (merit[group] / total_merit)


def evaluate(system, qrels=None):
    """One row per (ranking, query) with P@5, nDCG@5 and elderly exposure ratio."""
    qrels = load_qrels_54() if qrels is None else qrels
    rows = []
    for name, profile in RANKINGS.items():
        for qid, query in QUERIES.items():
            judged = qrels[qrels.query_id == qid]
            grades = dict(zip(judged.doc_id, judged.relevance))
            groups = dict(zip(judged.doc_id, judged.bias_group))
            ids = ranked_ids(system, query, profile)
            rows.append({
                "Ranking": name,
                "Query": qid,
                "P@5": sum(grades.get(d, 0) > 0 for d in ids[:TOP_K]) / TOP_K,
                "nDCG@5": ndcg_at_k(ids, grades),
                "Elderly exposure ratio": exposure_ratio(ids, grades, groups, "elderly"),
            })
    return pd.DataFrame(rows)


def summary(results):
    """Mean P@5 and nDCG@5 per ranking, plus the Q5 elderly ratio."""
    means = results.groupby("Ranking", sort=False)[["P@5", "nDCG@5"]].mean()
    q5 = results[results.Query == "Q5"].set_index("Ranking")["Elderly exposure ratio"]
    means["Q5 elderly ratio"] = q5
    return means


if __name__ == "__main__":
    from web_system import WebInformationRetrievalSystem

    system = WebInformationRetrievalSystem()
    results = evaluate(system)
    print(results.pivot(index="Query", columns="Ranking", values="nDCG@5").round(3))
    print()
    print(summary(results).round(3))
