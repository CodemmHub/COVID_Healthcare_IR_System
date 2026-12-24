
import math
from datetime import datetime

# Query rewriting disabled.
# from query_rewriting import rewrite_query

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from web_preprocessing import preprocess_web_text

from web_storage import (
    get_collection_hash,
    save_tfidf_index,
    load_tfidf_index
)


class WebInformationRetrieval:

    def __init__(self, documents):

        # Store the collected web documents.
        self.documents = documents

        # Initialise search results cache.
        self.search_cache = {}

        # Maximum number of cached searches.
        self.cache_limit = 100

        # Extract document content.
        self.document_texts = [
            document["content"]
            for document in self.documents
        ]

        # Generate a fingerprint for the document collection.
        self.collection_hash = get_collection_hash(documents)

        # Try to load the previously saved TF-IDF index.
        saved_index = load_tfidf_index(
            "web_search",
            self.collection_hash
        )

        if saved_index is not None:

            # Reuse the saved vectorizer.
            self.vectorizer = saved_index["vectorizer"]

            # Reuse the saved TF-IDF matrix.
            self.tfidf_matrix = saved_index["tfidf_matrix"]

        else:

            # Initialise the TF-IDF vectorizer.
            self.vectorizer = TfidfVectorizer(
                tokenizer=preprocess_web_text,
                preprocessor=None,
                token_pattern=None,
                lowercase=False
            )

            # Convert documents into TF-IDF vectors.
            self.tfidf_matrix = self.vectorizer.fit_transform(
                self.document_texts
            )

            # Save the vectorizer and TF-IDF matrix.
            save_tfidf_index(
                "web_search",
                self.vectorizer,
                self.tfidf_matrix,
                self.collection_hash
            )

        print(f"Indexed {len(self.documents)} documents.")
        print(f"Vocabulary size: {len(self.vectorizer.vocabulary_)}")

    def clear_cache(self):

        # Clear all cached search results.
        self.search_cache.clear()

        print("Search cache cleared.")

    def search(self, query, top_k=10, user_profile="patient"):

        # Query rewriting disabled: use the original query.
        original_query = query.strip()

        # Create a unique cache key using the original query.
        cache_key = (
            original_query.lower(),
            top_k,
            user_profile
        )

        # Return cached results if available.
        if cache_key in self.search_cache:
            print("Returning cached search results.")
            return self.search_cache[cache_key]

        # Convert the original query into a TF-IDF vector.
        query_vector = self.vectorizer.transform([original_query])

        # Calculate cosine similarity.
        similarity_scores = cosine_similarity(
            query_vector,
            self.tfidf_matrix
        ).flatten()

        # Rescale text relevance to 0-1.
        max_similarity = similarity_scores.max()

        # Calculate the maximum citation count.
        citation_counts = [
            document.get("citation_count")
            for document in self.documents
            if document.get("citation_count") is not None
        ]

        max_citations = max(citation_counts, default=0)

        # Get the current year.
        current_year = datetime.now().year

        # Prepare the ranking scores.
        ranking_scores = []

        # Calculate ranking scores for each document.
        for index, document in enumerate(self.documents):

            relevance_score = float(similarity_scores[index])

            normalised_relevance = (
                relevance_score / max_similarity
                if max_similarity > 0 else 0.0
            )

            peer_review_score = 0.0
            citation_score = 0.0
            recency_score = 0.0

            # Peer-review score.
            if document.get("peer_reviewed") is True:
                peer_review_score = 1.0

            elif document.get("peer_reviewed") is False:
                peer_review_score = 0.0

            # Normalised citation score.
            citation_count = document.get("citation_count")

            if citation_count is not None and max_citations > 0:
                citation_score = (
                    math.log1p(citation_count)
                    / math.log1p(max_citations)
                )

            # Recency score.
            publication_year = document.get("publication_date")

            if publication_year is not None:
                try:
                    publication_year = int(publication_year)
                    age = max(0, current_year - publication_year)
                    recency_score = 1 / (1 + age / 5)

                except (ValueError, TypeError):
                    recency_score = 0.0

            # Patient / Public ranking weights.
            if user_profile == "patient":

                final_score = (
                    0.50 * normalised_relevance
                    + 0.30 * peer_review_score
                    + 0.05 * citation_score
                    + 0.15 * recency_score
                )

            # Clinician ranking weights.
            elif user_profile == "clinician":

                final_score = (
                    0.50 * normalised_relevance
                    + 0.20 * peer_review_score
                    + 0.10 * citation_score
                    + 0.20 * recency_score
                )

            # Researcher ranking weights.
            elif user_profile == "researcher":

                final_score = (
                    0.50 * normalised_relevance
                    + 0.10 * peer_review_score
                    + 0.25 * citation_score
                    + 0.15 * recency_score
                )

            else:
                raise ValueError(
                    "Invalid user profile. Use 'patient', "
                    "'clinician' or 'researcher'."
                )

            ranking_scores.append({
                "index": index,
                "final_score": final_score,
                "relevance_score": relevance_score,
                "peer_review_score": peer_review_score,
                "citation_score": citation_score,
                "recency_score": recency_score
            })

        # Sort documents by their final ranking scores.
        ranked_indices = sorted(
            ranking_scores,
            key=lambda item: item["final_score"],
            reverse=True
        )

        # Prepare search results.
        results = []

        for ranking in ranked_indices:

            index = ranking["index"]

            # Exclude documents with zero TF-IDF similarity.
            if ranking["relevance_score"] <= 0:
                continue

            document = self.documents[index]

            results.append({
                "id": document["id"],
                "title": document["title"],
                "content": document["content"],
                "url": document["url"],
                "source": document["source"],

                # Article metadata.
                "peer_reviewed": document.get("peer_reviewed"),
                "citation_count": document.get("citation_count"),
                "publication_date": document.get("publication_date"),

                # Individual ranking components.
                "relevance_score": ranking["relevance_score"],
                "peer_review_score": ranking["peer_review_score"],
                "citation_score": ranking["citation_score"],
                "recency_score": ranking["recency_score"],

                # Final ranking score.
                "score": float(ranking["final_score"])
            })

            if len(results) == top_k:
                break

        # Remove the oldest cache entry if the cache is full.
        if len(self.search_cache) >= self.cache_limit:
            oldest_key = next(iter(self.search_cache))
            del self.search_cache[oldest_key]

        # Store the completed results in the cache.
        self.search_cache[cache_key] = results

        return results
