
from web_crawler import crawl_website
from web_retrieval import WebInformationRetrieval
from web_storage import save_documents, load_documents


# Try to load the saved document collection
documents = load_documents()


# Crawl the website only if no saved collection exists
if documents is None:

    print("\nNo saved collection found. Starting website crawl...\n")

    documents = crawl_website()

    # Save the collected documents
    save_documents(documents)


# Initialise the web information retrieval system
retrieval = WebInformationRetrieval(documents)


# Define a search query
query = "COVID-19 dexamethasone treatment"


# Search using the Patient / Public profile
print("\n========== PATIENT / PUBLIC RESULTS ==========\n")

patient_results = retrieval.search(
    query,
    top_k=5,
    user_profile="patient"
)

for rank, result in enumerate(patient_results, start=1):

    print(f"Rank: {rank}")
    print("Title:", result["title"])
    print("Final score:", round(result["score"], 4))
    print("URL:", result["url"])
    print("-" * 60)


# Search using the Clinician profile
print("\n========== CLINICIAN RESULTS ==========\n")

clinician_results = retrieval.search(
    query,
    top_k=5,
    user_profile="clinician"
)

for rank, result in enumerate(clinician_results, start=1):

    print(f"Rank: {rank}")
    print("Title:", result["title"])
    print("Final score:", round(result["score"], 4))
    print("URL:", result["url"])
    print("-" * 60)


# Search using the Researcher profile
print("\n========== RESEARCHER RESULTS ==========\n")

researcher_results = retrieval.search(
    query,
    top_k=5,
    user_profile="researcher"
)

for rank, result in enumerate(researcher_results, start=1):

    print(f"Rank: {rank}")
    print("Title:", result["title"])
    print("Final score:", round(result["score"], 4))
    print("URL:", result["url"])
    print("-" * 60)
