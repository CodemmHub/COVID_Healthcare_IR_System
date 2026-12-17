
import json
import hashlib
import joblib

from pathlib import Path


# Define the storage folder
STORAGE_DIR = Path("web_data")

# Define the document collection file
DOCUMENTS_FILE = STORAGE_DIR / "documents.json"

# Define the TF-IDF index folder
INDEX_DIR = STORAGE_DIR / "indexes"


def get_collection_hash(documents):

    # Convert the document collection into consistent JSON text
    document_data = json.dumps(
        documents,
        sort_keys=True,
        ensure_ascii=False
    )

    # Generate a unique fingerprint for the collection
    return hashlib.sha256(
        document_data.encode("utf-8")
    ).hexdigest()


def save_documents(documents):

    # Create the storage folder if it does not exist
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)

    # Save the collected documents as JSON
    with open(DOCUMENTS_FILE, "w", encoding="utf-8") as file:

        json.dump(
            documents,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"Saved {len(documents)} documents successfully.")


def load_documents():

    # Check whether the saved document collection exists
    if not DOCUMENTS_FILE.exists():

        print("No saved document collection found.")

        return None

    # Load the saved documents
    with open(DOCUMENTS_FILE, "r", encoding="utf-8") as file:

        documents = json.load(file)

    print(f"Loaded {len(documents)} saved documents.")

    return documents


def save_tfidf_index(
    index_name,
    vectorizer,
    tfidf_matrix,
    collection_hash
):

    # Create the index folder if it does not exist
    INDEX_DIR.mkdir(parents=True, exist_ok=True)

    # Define the index file path
    index_file = INDEX_DIR / f"{index_name}.joblib"

    # Store the vectorizer, matrix and collection fingerprint
    joblib.dump(
        {
            "vectorizer": vectorizer,
            "tfidf_matrix": tfidf_matrix,
            "collection_hash": collection_hash
        },
        index_file
    )

    print(f"Saved TF-IDF index: {index_name}")


def load_tfidf_index(index_name, collection_hash):

    # Define the index file path
    index_file = INDEX_DIR / f"{index_name}.joblib"

    # Check whether the saved index exists
    if not index_file.exists():

        print(f"No saved TF-IDF index found: {index_name}")

        return None

    # Load the saved index
    index_data = joblib.load(index_file)

    # Check whether the index belongs to the current documents
    if index_data.get("collection_hash") != collection_hash:

        print(f"Saved index is outdated: {index_name}")

        return None

    print(f"Loaded TF-IDF index: {index_name}")

    return index_data
