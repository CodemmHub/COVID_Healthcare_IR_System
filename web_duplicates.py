"""
Near-duplicate detection for the crawled collection (Week 5 task:
"handling of duplicates or spam").

Exact duplicates (same page at two addresses) are already stopped by the
crawler, which normalises every URL before visiting it.

Near-duplicates are different pages with almost the same text, for example a
preprint and its later published version. We compare articles by "shingles":
every run of 5 consecutive words. Two articles that share most of their
shingles are near-duplicates (Broder, 1997).

Similarity = Jaccard = shared shingles / all distinct shingles of both.
At or above DUPLICATE_THRESHOLD we keep one copy: the peer-reviewed one if
only one is peer-reviewed, otherwise the more cited one.

Run:  python web_duplicates.py
"""

import re
from itertools import combinations


SHINGLE_SIZE = 5            # words per shingle
DUPLICATE_THRESHOLD = 0.8   # Jaccard similarity that counts as a duplicate


def shingles(text, size=SHINGLE_SIZE):
    """Set of all runs of `size` consecutive words in the text."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {" ".join(words[i:i + size]) for i in range(len(words) - size + 1)}


def jaccard(a, b):
    """Share of shingles two sets have in common (0 = none, 1 = identical)."""
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def find_near_duplicates(documents, threshold=DUPLICATE_THRESHOLD):
    """Every pair of articles at or above the threshold, most similar first."""
    sets = {doc["id"]: shingles(doc["content"]) for doc in documents}
    pairs = []
    for a, b in combinations(sets, 2):
        score = jaccard(sets[a], sets[b])
        if score >= threshold:
            pairs.append((a, b, score))
    return sorted(pairs, key=lambda pair: pair[2], reverse=True)


def _keep_score(doc):
    """Which copy to keep: peer-reviewed first, then more citations."""
    return (doc.get("peer_reviewed") is True, doc.get("citation_count") or 0)


def remove_near_duplicates(documents, threshold=DUPLICATE_THRESHOLD):
    """Return (kept documents, list of removed ids with the id they duplicate)."""
    by_id = {doc["id"]: doc for doc in documents}
    removed = {}
    for a, b, score in find_near_duplicates(documents, threshold):
        if a in removed or b in removed:
            continue
        keep, drop = (a, b) if _keep_score(by_id[a]) >= _keep_score(by_id[b]) else (b, a)
        removed[drop] = (keep, score)
    kept = [doc for doc in documents if doc["id"] not in removed]
    return kept, [(drop, keep, score) for drop, (keep, score) in removed.items()]


if __name__ == "__main__":
    from web_storage import load_documents

    docs = load_documents() or []
    pairs = find_near_duplicates(docs)
    print(f"{len(docs)} documents, {len(pairs)} near-duplicate pairs "
          f"(threshold {DUPLICATE_THRESHOLD})")
    for a, b, score in pairs:
        print(f"  {a} ~ {b}: {score:.2f}")
