
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from web_preprocessing import preprocess_web_text

from web_storage import (
    get_collection_hash,
    save_tfidf_index,
    load_tfidf_index
)


class RelatedArticles:

    def __init__(self, documents):

        self.documents = documents

        self.document_texts = [
            document["content"]
            for document in self.documents
        ]

        # Identify this exact document collection.
        self.collection_hash = get_collection_hash(documents)

        # Try to load the previously saved recommendation index.
        saved_index = load_tfidf_index(
            "related_articles",
            self.collection_hash
        )

        if saved_index is not None:

            self.vectorizer = saved_index["vectorizer"]
            self.tfidf_matrix = saved_index["tfidf_matrix"]

        else:

            # Build a new TF-IDF index if none exists
            # or if the document collection has changed.
            self.vectorizer = TfidfVectorizer(
                tokenizer=preprocess_web_text,
                preprocessor=None,
                token_pattern=None,
                lowercase=False
            )

            self.tfidf_matrix = self.vectorizer.fit_transform(
                self.document_texts
            )

            # Save the newly created index.
            save_tfidf_index(
                "related_articles",
                self.vectorizer,
                self.tfidf_matrix,
                self.collection_hash
            )

        self.id_to_index = {
            document["id"]: index
            for index, document in enumerate(self.documents)
        }

        self.url_to_index = {
            self.normalise_url(document["url"]): index
            for index, document in enumerate(self.documents)
        }

        print(
            f"Related Articles system initialised "
            f"with {len(self.documents)} documents."
        )

        print(
            f"Related Articles vocabulary size: "
            f"{len(self.vectorizer.vocabulary_)}"
        )

    @staticmethod
    def normalise_url(url):

        if not url:
            return ""

        return url.split("#")[0].rstrip("/").lower()

    def get_link_score(self, current_document, candidate_document):

        current_url = self.normalise_url(
            current_document.get("url", "")
        )

        candidate_url = self.normalise_url(
            candidate_document.get("url", "")
        )

        current_links = current_document.get("links", [])
        candidate_links = candidate_document.get("links", [])

        # Check whether the current article links to the candidate.
        links_from_current = any(
            self.normalise_url(link) == candidate_url
            or link == candidate_document["id"]
            for link in current_links
        )

        # Check whether the candidate links back to the current article.
        links_to_current = any(
            self.normalise_url(link) == current_url
            or link == current_document["id"]
            for link in candidate_links
        )

        if links_from_current or links_to_current:
            return 1.0

        return 0.0

    def get_related_articles(self, article_id, top_k=5):

        if article_id not in self.id_to_index:

            raise ValueError(
                f"Article ID '{article_id}' was not found."
            )

        current_index = self.id_to_index[article_id]

        current_document = self.documents[current_index]

        # Calculate content similarity against every article.
        similarity_scores = cosine_similarity(
            self.tfidf_matrix[current_index],
            self.tfidf_matrix
        ).flatten()

        related_results = []

        for index, candidate_document in enumerate(self.documents):

            # Do not recommend the article itself.
            if index == current_index:
                continue

            content_score = float(similarity_scores[index])

            link_score = self.get_link_score(
                current_document,
                candidate_document
            )

            # Combine content similarity and website links.
            final_score = (
                0.75 * content_score
                + 0.25 * link_score
            )

            # Skip articles with neither content similarity nor links.
            if content_score <= 0 and link_score == 0:
                continue

            if link_score > 0 and content_score > 0:
                reason = "Content similarity and website link"

            elif link_score > 0:
                reason = "Website link"

            else:
                reason = "Content similarity"

            related_results.append({

                "id": candidate_document["id"],

                "title": candidate_document["title"],

                "url": candidate_document["url"],

                "content_score": content_score,

                "link_score": link_score,

                "score": final_score,

                "reason": reason

            })

        # Highest combined scores appear first.
        related_results.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        return related_results[:top_k]
