
"""
Learns document preferences from the 54 relevance-judged articles.
A higher relevance grade should receive a higher predicted ranking score.
"""

import numpy as np
import pandas as pd

from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from web_preprocessing import preprocess_web_text


class PairwiseRanker:

    def __init__(self):
        self.model = LogisticRegression(
            max_iter=1000,
            random_state=42
        )

        self.vectorizer = TfidfVectorizer(
            tokenizer=preprocess_web_text,
            preprocessor=None,
            token_pattern=None,
            lowercase=False
        )

        self.is_trained = False

    def extract_features(self, query, documents):
        """
        Convert documents into numerical feature vectors
        for a particular query.
        """

        texts = [doc.get("content", "") for doc in documents]

        # Fit TF-IDF on the current article collection
        document_matrix = self.vectorizer.fit_transform(texts)

        query_vector = self.vectorizer.transform([query])

        similarities = cosine_similarity(
            query_vector,
            document_matrix
        ).flatten()

        # Normalise citation counts
        citation_counts = [
            doc.get("citation_count") or 0
            for doc in documents
        ]

        max_citations = max(citation_counts, default=0)

        current_year = pd.Timestamp.now().year

        features = []

        for i, doc in enumerate(documents):

            # Text relevance
            text_score = float(similarities[i])

            # Peer review
            peer_reviewed = (
                1.0 if doc.get("peer_reviewed") is True else 0.0
            )

            # Citation score
            citation_count = doc.get("citation_count") or 0

            citation_score = (
                np.log1p(citation_count) / np.log1p(max_citations)
                if max_citations > 0 else 0.0
            )

            # Publication recency
            try:
                year = int(doc.get("publication_date"))
                age = max(0, current_year - year)
                recency_score = 1 / (1 + age / 5)

            except (ValueError, TypeError):
                recency_score = 0.0

            features.append([
                text_score,
                peer_reviewed,
                citation_score,
                recency_score
            ])

        return np.array(features)


    def generate_training_pairs(self, features, documents, qrels, query_id):
        """
        Generate pairwise training examples for one query.

        Label 1: first document should rank higher.
        Label 0: second document should rank higher.
        """

        query_qrels = qrels[
            qrels["query_id"] == query_id
        ]

        # Match each article ID to its feature vector
        feature_map = {
            str(doc["id"]): features[i]
            for i, doc in enumerate(documents)
        }

        # Keep only articles with relevance judgements
        relevance = {
            str(row["doc_id"]): int(row["relevance"])
            for _, row in query_qrels.iterrows()
        }

        document_ids = [
            doc_id for doc_id in relevance
            if doc_id in feature_map
        ]

        X_pairs = []
        y_pairs = []

        for i in range(len(document_ids)):

            for j in range(i + 1, len(document_ids)):

                doc_a = document_ids[i]
                doc_b = document_ids[j]

                grade_a = relevance[doc_a]
                grade_b = relevance[doc_b]

                # Skip documents with equal relevance
                if grade_a == grade_b:
                    continue

                difference = (
                    feature_map[doc_a] - feature_map[doc_b]
                )

                if grade_a > grade_b:
                    preferred_difference = difference
                else:
                    preferred_difference = -difference

                # Both orientations of the preference pair
                X_pairs.append(preferred_difference)
                y_pairs.append(1)

                X_pairs.append(-preferred_difference)
                y_pairs.append(0)

        return np.array(X_pairs), np.array(y_pairs)


    def train(self, documents, qrels, queries):
        """
        Train the pairwise Logistic Regression model
        using all available query-document relevance judgements.
        """

        X_all = []
        y_all = []

        for query_id, query_text in queries.items():

            # Extract article features for this query
            features = self.extract_features(
                query_text,
                documents
            )

            # Generate preference pairs
            X_pairs, y_pairs = self.generate_training_pairs(
                features,
                documents,
                qrels,
                query_id
            )

            if len(X_pairs) == 0:
                continue

            X_all.extend(X_pairs)
            y_all.extend(y_pairs)

        X_all = np.array(X_all)
        y_all = np.array(y_all)

        if len(X_all) == 0 or len(np.unique(y_all)) < 2:
            raise ValueError(
                "Not enough preference pairs to train the model."
            )

        # Fit the model
        self.model.fit(X_all, y_all)

        self.is_trained = True

        print("Pairwise ranking model trained successfully.")
        print("Training pairs:", len(X_all))

        return self

    def rank(self, query, documents, top_k=10):
        """
        Rank documents using the learned pairwise preference model.
        """

        if not self.is_trained:
            raise RuntimeError(
                "The pairwise model must be trained before ranking."
            )

        # Extract features for the new query
        features = self.extract_features(
            query,
            documents
        )

        # Calculate each document's learned ranking score.
        # The model's coefficients represent the learned feature weights.
        scores = self.model.decision_function(features)

        # Sort documents from highest to lowest score
        ranked_indices = np.argsort(scores)[::-1]

        results = []

        for index in ranked_indices[:top_k]:

            result = documents[index].copy()

            result["pairwise_score"] = float(scores[index])

            results.append(result)

        return results
