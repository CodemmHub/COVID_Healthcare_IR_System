
from web_crawler import crawl_website

from web_storage import (
    load_documents,
    save_documents
)

from web_retrieval import WebInformationRetrieval
from web_duplicates import remove_near_duplicates
from related_articles import RelatedArticles


class WebInformationRetrievalSystem:

    def __init__(self):

        print("\n" + "=" * 70)
        print("INITIALISING WEB INFORMATION RETRIEVAL SYSTEM")
        print("=" * 70)

        # ------------------------------------------
        # 1. LOAD THE DOCUMENT COLLECTION
        # ------------------------------------------

        self.documents = load_documents()

        # Crawl and save documents only if no collection exists.
        if self.documents is None:

            print("\nNo saved collection found.")
            print("Starting website crawl...\n")

            self.documents = crawl_website()

            save_documents(self.documents)

        # Remove near-duplicate articles before indexing (Week 5 task)
        self.documents, self.removed_duplicates = remove_near_duplicates(
            self.documents
        )

        print(
            f"Near-duplicates removed: {len(self.removed_duplicates)}"
        )

        print(
            f"\nDocument collection ready: "
            f"{len(self.documents)} documents."
        )

        # ------------------------------------------
        # 2. INITIALISE MAIN SEARCH ENGINE
        # ------------------------------------------

        print("\nInitialising main search engine...")

        self.search_engine = WebInformationRetrieval(
            self.documents
        )

        # ------------------------------------------
        # 3. INITIALISE RELATED ARTICLES
        # ------------------------------------------

        print("\nInitialising Related Articles system...")

        self.related_articles = RelatedArticles(
            self.documents
        )

        print("\n" + "=" * 70)
        print("WEB INFORMATION RETRIEVAL SYSTEM READY")
        print("=" * 70)

    # ==============================================
    # MAIN SEARCH
    # ==============================================

    def search(
        self,
        query,
        top_k=10,
        user_profile="patient"
    ):

        """
        Search the website's document collection.

        Parameters:
            query: User's search query.
            top_k: Number of search results.
            user_profile: patient, clinician, or researcher.

        Returns:
            Ranked search results.
        """

        if not query or not query.strip():

            raise ValueError(
                "Search query cannot be empty."
            )

        return self.search_engine.search(
            query=query,
            top_k=top_k,
            user_profile=user_profile
        )

    # ==============================================
    # RELATED ARTICLES
    # ==============================================

    def get_related_articles(
        self,
        article_id,
        top_k=5
    ):

        """
        Find articles related to a selected article.

        Recommendations use content similarity
        and website hyperlink connections.
        """

        return self.related_articles.get_related_articles(
            article_id=article_id,
            top_k=top_k
        )

    # ==============================================
    # COMBINED RETRIEVAL WORKFLOW
    # ==============================================

    def search_with_related(
        self,
        query,
        top_k=10,
        user_profile="patient",
        selected_article_id=None,
        related_top_k=5
    ):

        """
        Run the main search and optionally retrieve
        Related Articles for a selected article.

        Related Articles are independent of the
        selected user profile.
        """

        search_results = self.search(
            query=query,
            top_k=top_k,
            user_profile=user_profile
        )

        related_results = []

        if selected_article_id is not None:

            related_results = self.get_related_articles(
                article_id=selected_article_id,
                top_k=related_top_k
            )

        return {
            "query": query,
            "user_profile": user_profile,
            "search_results": search_results,
            "related_articles": related_results
        }


# ==============================================
# BASIC SYSTEM TEST
# ==============================================

if __name__ == "__main__":

    system = WebInformationRetrievalSystem()

    print("\n\nMAIN SEARCH TEST")
    print("=" * 70)

    query = "dexamethasone treatment for COVID-19"

    profile = "patient"

    results = system.search(
        query=query,
        top_k=5,
        user_profile=profile
    )

    print(f"\nQuery: {query}")
    print(f"User profile: {profile}")
    print("\nSearch results:")
    print("-" * 70)

    for rank, result in enumerate(results, start=1):

        print(f"\nRank: {rank}")

        print(result)

        print("-" * 70)

    # ------------------------------------------
    # RELATED ARTICLES TEST
    # ------------------------------------------

    print("\n\nRELATED ARTICLES TEST")
    print("=" * 70)

    article_id = "ocguwlam"

    related_results = system.get_related_articles(
        article_id=article_id,
        top_k=5
    )

    print(f"\nSelected article ID: {article_id}")

    for rank, result in enumerate(related_results, start=1):

        print(f"\nRank: {rank}")
        print(f"Title: {result['title']}")
        print(f"Article ID: {result['id']}")
        print(f"Content similarity: {result['content_score']:.4f}")
        print(f"Website link score: {result['link_score']:.4f}")
        print(f"Combined score: {result['score']:.4f}")
        print(f"Reason: {result['reason']}")
        print(f"URL: {result['url']}")

    print("\n" + "=" * 70)
    print("INTEGRATED SYSTEM TEST COMPLETED")
    print("=" * 70)
