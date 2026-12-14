import requests
from bs4 import BeautifulSoup
from ddgs import DDGS
from urllib.parse import urlparse, urlunparse
import hashlib
from web_preprocessing import preprocess_web_text


# COVID-19 healthcare search queries

SEARCH_QUERIES = {
    "Q1": "Does dexamethasone reduce mortality and mechanical ventilation duration in patients with ARDS?",

    "Q2": "What are the benefits and risks of corticosteroid treatment in patients with severe COVID-19 pneumonia?",

    "Q3": "Can oral prednisone prevent hospitalization in patients with mild COVID-19 pneumonia treated as outpatients?",

    "Q4": "Is remdesivir effective in reducing the time to clinical improvement in hospitalized adults with severe COVID-19?",

    "Q5": "Are corticosteroids effective and safe for treating elderly patients with COVID-19?"
}

MAX_RESULTS_PER_QUERY = 10
MAX_DOCUMENTS_PER_QUERY = 5


def search_web(query):

    # Create an empty list to store search results
    results = []

    # Attempt to search the web using Google
    try:

        # Open a DDGS search session
        with DDGS(timeout=15) as ddgs:

            # Search Google for webpages matching the query
            search_results = ddgs.text(
                query,
                max_results=MAX_RESULTS_PER_QUERY,
                backend="google"
            )

            # Store the returned search results
            results = list(search_results)

    # Handle search provider errors and timeouts
    except Exception as e:

        # Display the search error
        print(f"Search failed for '{query}': {e}")

    # Return the search results
    return results


def fetch_webpage(url):

    # Attempt to retrieve the webpage
    try:
        response = requests.get(
            url,
            timeout=10,
            headers={
                "User-Agent": "COVIDHealthcareIRBot/1.0"
            }
        )

        # Check whether the website allows our request
        response.raise_for_status()

        # Return the downloaded HTML
        return response.text

    # Handle HTTP errors, including 403 and 404
    except requests.HTTPError as e:

        # Display the HTTP status code
        print(f"HTTP error: {e}")

        # Skip webpages that refuse access
        return None

    # Handle other connection-related errors
    except requests.RequestException as e:

        # Display connection errors
        print(f"Connection error for {url}: {e}")

        return None


def extract_webpage_content(html):

    # Check whether HTML content was successfully provided
    if not html:
        return None

    # Parse the HTML using BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")

    # Extract the webpage title
    title = soup.title.get_text(strip=True) if soup.title else "No title available"

    # Remove elements that do not contain useful article content
    for element in soup(["script", "style", "nav", "footer", "header"]):
        element.decompose()

    # Extract all paragraph text from the webpage
    paragraphs = soup.find_all("p")

    # Combine the paragraph text into one string
    content = " ".join(
        paragraph.get_text(separator=" ", strip=True)
        for paragraph in paragraphs
    )

    # Return the extracted title and content
    return {
        "title": title,
        "content": content
    }


def create_web_document(url, query_id, query):

    # Download the webpage HTML
    html = fetch_webpage(url)

    # Extract the webpage title and content
    extracted_data = extract_webpage_content(html)

    # Check whether extraction was successful
    if not extracted_data:
        return None

    # Extract the website domain from the URL
    domain = urlparse(url).netloc

    # Preprocess the extracted webpage content
    processed_content = preprocess_web_text(
        extracted_data["content"]
    )

    # Create a structured document containing webpage information
    document = {
        "id": url,
        "title": extracted_data["title"],
        "content": extracted_data["content"],
        "processed_content": processed_content,
        "url": url,
        "query_id": query_id,
        "query": query,
        "source": domain
    }

    # Return the completed document
    return document

def normalize_url(url):

    # Parse the URL into its individual components
    parsed_url = urlparse(url)

    # Remove query parameters and fragments
    normalized_url = parsed_url._replace(
        query="",
        fragment=""
    )

    # Return the normalized URL
    return urlunparse(normalized_url).rstrip("/")

def calculate_content_hash(content):

    # Create a SHA-256 hash from the document text
    content_hash = hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()

    # Return the content hash
    return content_hash


def collect_web_documents(results, query_id, query):

    # Store successfully collected documents
    documents = []

    # Keep track of URLs and content hashes already collected
    seen_urls = set()
    seen_hashes = set()

    # Process each search result
    for result in results:

        # Stop when we have collected five documents
        if len(documents) >= MAX_DOCUMENTS_PER_QUERY:
            break

        # Extract and normalize the webpage URL
        url = result["href"]
        normalized_url = normalize_url(url)

        # Skip URLs that have already been collected
        if normalized_url in seen_urls:
            continue

        # Record the URL to prevent processing it again
        seen_urls.add(normalized_url)

        # Download and extract the webpage
        document = create_web_document(url, query_id, query)

        # Skip inaccessible pages or pages without useful text
        if not document or not document["content"].strip():
            continue

        # Calculate a hash of the extracted content
        content_hash = calculate_content_hash(document["content"])

        # Skip documents with identical content
        if content_hash in seen_hashes:
            continue

        # Record the content hash
        seen_hashes.add(content_hash)

        # Add the document to the collection
        documents.append(document)

    # Return all successfully collected documents
    return documents


if __name__ == "__main__":

    # Select the first research question
    query_id = "Q1"
    query = SEARCH_QUERIES[query_id]

    # Search the web for the selected question
    search_results = search_web(query)

    # Collect up to five usable documents
    documents = collect_web_documents(
        search_results,
        query_id,
        query
    )

    # Display the collected documents
    print(f"\nCollected {len(documents)} documents:\n")

    for document in documents:
        print("Title:", document["title"])
        print("Source:", document["source"])
        print("URL:", document["url"])
        print("-" * 60)