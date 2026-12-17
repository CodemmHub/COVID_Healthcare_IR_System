
from related_articles import RelatedArticles

from web_crawler import crawl_website

from web_storage import (
    load_documents,
    save_documents
)


# ==========================================
# 1. LOAD THE DOCUMENT COLLECTION
# ==========================================

documents = load_documents()

# If no saved collection exists, crawl the website.
if documents is None:

    print("\nNo saved collection found.")
    print("Starting website crawl...\n")

    documents = crawl_website()

    save_documents(documents)


# ==========================================
# 2. INITIALISE RELATED ARTICLES
# ==========================================

related_articles = RelatedArticles(documents)


# ==========================================
# 3. SELECT THE ARTICLE
# ==========================================

article_id = "ocguwlam"

print("\n" + "=" * 70)
print("RELATED ARTICLES TEST")
print("=" * 70)

print(f"\nSelected article ID: {article_id}")


# Find the selected article.
selected_article = next(
    (
        document
        for document in documents
        if document["id"] == article_id
    ),
    None
)


if selected_article is None:

    print("\nSelected article was not found.")

else:

    print(f"Selected article: {selected_article['title']}")

    # ==========================================
    # 4. GET RELATED ARTICLES
    # ==========================================

    results = related_articles.get_related_articles(
        article_id,
        top_k=5
    )

    print("\n" + "=" * 70)
    print("TOP 5 RELATED ARTICLES")
    print("=" * 70)


    # ==========================================
    # 5. DISPLAY RESULTS
    # ==========================================

    if not results:

        print("\nNo related articles were found.")

    else:

        for rank, result in enumerate(results, start=1):

            print(f"\nRank: {rank}")

            print(f"Title: {result['title']}")

            print(f"Article ID: {result['id']}")

            print(
                "Content similarity:",
                round(result["content_score"], 4)
            )

            print(
                "Website link score:",
                round(result["link_score"], 4)
            )

            print(
                "Combined score:",
                round(result["score"], 4)
            )

            print(
                "Reason:",
                result["reason"]
            )

            print(
                "URL:",
                result["url"]
            )

            print("-" * 70)


print("\nRelated Articles test completed.")
