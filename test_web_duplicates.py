"""Checks the near-duplicate detector without needing the website."""

from web_duplicates import jaccard, shingles, remove_near_duplicates

text = ("dexamethasone reduced mortality in hospitalised patients with covid-19 "
        "who were receiving oxygen or invasive mechanical ventilation in the trial")

docs = [
    {"id": "preprint", "content": text, "peer_reviewed": False, "citation_count": 5},
    {"id": "published", "content": text + " final version", "peer_reviewed": True, "citation_count": 900},
    {"id": "other", "content": "remdesivir shortened time to recovery in adults", "peer_reviewed": True, "citation_count": 50},
]

assert jaccard(shingles(text), shingles(text)) == 1.0
assert jaccard(shingles(text), shingles("completely different words here today")) == 0.0

kept, removed = remove_near_duplicates(docs)
kept_ids = [d["id"] for d in kept]
assert kept_ids == ["published", "other"], kept_ids          # preprint dropped
assert removed[0][0] == "preprint" and removed[0][1] == "published"

print("All near-duplicate tests passed.")
