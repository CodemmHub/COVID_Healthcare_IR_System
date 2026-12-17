"""
Checks the crawler's page parsing offline, on a small copy of one article page.
Replaces web_test.py, which tested the old Google-based version.

What it proves:
- metadata (type, year, citations) is read correctly
- a preprint is marked not peer-reviewed
- the "See also" box is NOT indexed as article text (boilerplate removal),
  but its links ARE followed by the crawler
"""

from web_crawler import extract_webpage_content, normalize_url

PAGE_URL = "https://irteam.nabindahal.info.np/articles/aaaa1111.html"

SAMPLE_HTML = """
<html><head><title>Sample</title></head><body>
<article data-doc-id="aaaa1111">
  <h1>Dexamethasone in Hospitalized Patients</h1>
  <dl class="source">
    <dt>Source type:</dt> <dd>Preprint (medRxiv), not peer-reviewed in this version</dd>
    <dt>Publication year:</dt> <dd>2020</dd>
    <dt>Citations:</dt> <dd>120 (OpenAlex, December 2026)</dd>
  </dl>
  <div class="abstract"><p>Dexamethasone lowered 28-day mortality.</p></div>
</article>
<nav class="related" aria-label="See also">
  <h2>See also</h2>
  <ul><li><a href="bbbb2222.html">Remdesivir for Severe Covid-19</a></li></ul>
</nav>
</body></html>
"""

doc = extract_webpage_content(SAMPLE_HTML, PAGE_URL)

assert doc["id"] == "aaaa1111"
assert doc["title"] == "Dexamethasone in Hospitalized Patients"
assert doc["publication_date"] == "2020"
assert doc["citation_count"] == 120
assert doc["peer_reviewed"] is False

# Boilerplate: the related article's title must not leak into the content
assert "Remdesivir" not in doc["content"], doc["content"]
assert doc["content"] == "Dexamethasone lowered 28-day mortality."

# ...but its link is still found, so the crawler can follow it
assert doc["links"] == ["https://irteam.nabindahal.info.np/articles/bbbb2222.html"]

# URL normalisation removes fragments, queries and trailing slashes
assert normalize_url(PAGE_URL + "?ref=x#top") == PAGE_URL

print("All crawler parsing tests passed.")
