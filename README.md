# COVID-19 Healthcare Information Retrieval System

CS 3308 Information Retrieval group project (University of the People):
*Designing and Evaluating a Real-World Information Retrieval System*.

A small search engine for 54 COVID-19 research articles. It crawls the articles
from the team's test website, indexes them with TF-IDF, ranks them for patients,
clinicians and researchers, learns a ranking from TREC-COVID judgements, and
checks itself for quality (Precision@5, nDCG@5), fairness (exposure) and speed (caching).

**Live app:** https://covid-ir-group.streamlit.app/

## Run it

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The first run crawls the 54 articles and saves them, with the indexes, in `web_data/`.
Delete `web_data/` to force a fresh crawl and index (needed after changing preprocessing).

## Where things are

| Week (report chapter) | Main files |
|---|---|
| Week 4 (Ch 2): metrics, interleaving, fairness | `retrieval.py`, `retrieval_bm25.py`, `precision.py`, `ndcg.py`, `interleaving.py`, `fairness.py`, `app_pages/w4_*.py` |
| Week 5 (Ch 3): crawling, indexing, personalisation | `web_crawler.py`, `web_retrieval.py`, `web_duplicates.py`, `related_articles.py`, `web_gui.py`, `week5_evaluation.py` |
| Week 6 (Ch 4): learning to rank, caching, query rewriting | `train_pairwise.py`, `evaluate_pairwise.py`, `pairwise_gui.py`, `query_rewriting.py`, `benchmark_cache.py`, `app_pages/w6_*.py` |
| Shared app | `app.py` (menu), `app_shared.py` (loading + page header), `app_content.py` (team, page text, links) |

Tests: `python test_<name>.py` for each `test_*.py` file.
