
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from web_preprocessing import preprocess_web_text


class WebInformationRetrieval:

    def __init__(self, documents):

        # Store the collected web documents
        self.documents = documents

        # Extract document content
        self.document_texts = [
            document["content"]
            for document in self.documents
        ]

        # Initialise the TF-IDF vectorizer
        self.vectorizer = TfidfVectorizer(
            tokenizer=preprocess_web_text,
            preprocessor=None,
            token_pattern=None,
            lowercase=False
        )

        # Convert documents into TF-IDF vectors
        self.tfidf_matrix = self.vectorizer.fit_transform(
            self.document_texts
        )

        print(f"Indexed {len(self.documents)} documents.")
        print(f"Vocabulary size: {len(self.vectorizer.vocabulary_)}")


    def search(self, query, top_k=10):

        # Convert the search query into a TF-IDF vector
        query_vector = self.vectorizer.transform([query])

        # Calculate cosine similarity
        similarity_scores = cosine_similarity(
            query_vector,
            self.tfidf_matrix
        ).flatten()

        # Sort documents by similarity (highest first)
        ranked_indices = similarity_scores.argsort()[::-1]

        # Prepare search results
        results = []

        for index in ranked_indices:

            score = similarity_scores[index]

            # Exclude documents with zero similarity
            if score <= 0:
                continue

            results.append({
                "id": self.documents[index]["id"],
                "title": self.documents[index]["title"],
                "content": self.documents[index]["content"],
                "url": self.documents[index]["url"],
                "source": self.documents[index]["source"],
                "score": float(score)
            })

            if len(results) == top_k:
                break

        return results
