
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, urlunparse

from web_preprocessing import preprocess_web_text


# Starting URL for the virtual web environment
START_URL = "https://irteam.nabindahal.info.np/articles/ocguwlam.html"

# Website domain that the crawler is allowed to visit
ALLOWED_DOMAIN = "irteam.nabindahal.info.np"

# Maximum number of articles to collect
MAX_DOCUMENTS = 54


def fetch_webpage(url):

    # Attempt to retrieve the webpage
    try:
        response = requests.get(
            url,
            timeout=15,
            headers={
                "User-Agent": "COVIDHealthcareIRBot/1.0"
            }
        )

        # Check whether the request was successful
        response.raise_for_status()

        # Detect the webpage's character encoding
        response.encoding = response.apparent_encoding

        # Return the correctly decoded HTML
        return response.text
    
    # Handle HTTP errors
    except requests.HTTPError as e:

        print(f"HTTP error: {e}")
        return None

    # Handle connection errors and timeouts
    except requests.RequestException as e:

        print(f"Connection error for {url}: {e}")
        return None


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


def get_article_links(soup, current_url):

    # Store links to other articles
    article_links = []

    # Find all hyperlinks on the webpage
    for link in soup.find_all("a", href=True):

        # Convert relative links into complete URLs
        article_url = urljoin(current_url, link["href"])

        # Extract URL information
        parsed_url = urlparse(article_url)

        # Only keep links within our virtual website
        if (
            parsed_url.hostname == ALLOWED_DOMAIN
            and parsed_url.path.startswith("/articles/")
            and parsed_url.path.endswith(".html")
        ):

            # Add the normalised URL
            article_links.append(normalize_url(article_url))

    # Return unique article links
    return list(set(article_links))


def extract_webpage_content(html, url):

    # Check whether HTML content was successfully provided
    if not html:
        return None

    # Parse the HTML using BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")

    # Find the main article element
    article_element = soup.find("article")

    # Extract the article title
    title_element = article_element.find("h1") if article_element else soup.find("h1")

    if title_element:
        title = title_element.get_text(strip=True)

    elif soup.title:
        title = soup.title.get_text(strip=True)

    else:
        title = "No title available"

    # Extract the TREC-COVID document ID
    document_id = (
        article_element.get("data-doc-id")
        if article_element else None
    )

    # Find the metadata section inside the article
    metadata_section = (
        article_element.find("dl", class_="source")
        if article_element else None
    )

    # Store the extracted metadata
    metadata = {}

    # Extract metadata values from their corresponding labels
    if metadata_section:

        # Find all metadata labels
        for label in metadata_section.find_all("dt"):

            # Get the metadata field name
            field_name = label.get_text(strip=True).lower()

            # Get the corresponding metadata value
            value_element = label.find_next_sibling("dd")

            if value_element:

                value = value_element.get_text(strip=True)

                # Store the metadata using its field name
                metadata[field_name] = value

    # Extract the source type
    publication_type = metadata.get("source type:")

    # Extract the publisher or journal name
    publisher = metadata.get("published in:")

    # Extract the publication year
    publication_date = metadata.get("publication year:")

    # Extract the citation count
    citation_text = metadata.get("citations:")

    # Convert the citation count into an integer
    citation_count = None

    if citation_text:

        try:
            citation_count = int(citation_text.split()[0])

        except (ValueError, IndexError):
            citation_count = None

    # Determine whether the article is peer-reviewed
    peer_reviewed = None

    if publication_type:

        if "preprint" in publication_type.lower():
            peer_reviewed = False

        elif "journal article" in publication_type.lower():
            peer_reviewed = True

    # Find article links before removing navigation sections
    article_links = get_article_links(soup, url)

    # Extract article paragraphs only
    if article_element:

        # Find the abstract section
        abstract_element = article_element.find(
            "div",
            class_="abstract"
        )

        if abstract_element:

            paragraphs = abstract_element.find_all("p")

        else:

            paragraphs = article_element.find_all("p")

    else:

        paragraphs = soup.find_all("p")

    # Combine the paragraph text into one string
    content = " ".join(
        paragraph.get_text(separator=" ", strip=True)
        for paragraph in paragraphs
    )

    # Return the extracted information
    return {
        "id": document_id,
        "title": title,
        "content": content,
        "links": article_links,
        "citation_count": citation_count,
        "publication_date": publication_date,
        "publication_type": publication_type,
        "peer_reviewed": peer_reviewed,
        "publisher": publisher
    }


def create_web_document(url):

    # Download the webpage HTML
    html = fetch_webpage(url)

    # Extract the article information
    extracted_data = extract_webpage_content(html, url)

    # Check whether extraction was successful
    if not extracted_data:
        return None

    # Check whether useful article content was extracted
    if not extracted_data["content"].strip():
        return None

    # Extract the website domain
    domain = urlparse(url).netloc

    # Preprocess the extracted article content
    processed_content = preprocess_web_text(
        extracted_data["content"]
    )

    # Create a structured document
    document = {
        # Use the TREC-COVID document ID, or the URL if unavailable
        "id": extracted_data["id"] or url,

        # Store the article information
        "title": extracted_data["title"],
        "content": extracted_data["content"],
        "processed_content": processed_content,

        # Store the webpage information
        "url": url,
        "source": domain,
        "links": extracted_data["links"],

        # Store the extracted article metadata
        "citation_count": extracted_data["citation_count"],
        "publication_date": extracted_data["publication_date"],
        "publication_type": extracted_data["publication_type"],
        "peer_reviewed": extracted_data["peer_reviewed"],
        "publisher": extracted_data["publisher"],

        # Number of articles linking to this document
        "incoming_links": 0
    }

    # Return the completed document
    return document


def crawl_website():

    # Store successfully collected documents
    documents = []

    # Store URLs that have already been visited
    visited_urls = set()

    # Start crawling from the designated starting page
    urls_to_visit = [START_URL]

    # Keep track of which articles link to other articles
    link_graph = {}

    # Continue until there are no more links or the limit is reached
    while urls_to_visit and len(documents) < MAX_DOCUMENTS:

        # Get the next URL from the collection
        current_url = urls_to_visit.pop(0)

        # Normalise the URL
        current_url = normalize_url(current_url)

        # Skip URLs that have already been visited
        if current_url in visited_urls:
            continue

        # Record the URL as visited
        visited_urls.add(current_url)

        print(f"Crawling: {current_url}")

        # Download and extract the article
        document = create_web_document(current_url)

        # Skip inaccessible or unusable pages
        if not document:
            continue

        # Store the article links
        link_graph[current_url] = document["links"]

        # Add the document to the collection
        documents.append(document)

        # Add newly discovered article links to the crawling queue
        for link in document["links"]:

            if link not in visited_urls and link not in urls_to_visit:
                urls_to_visit.append(link)

    # Calculate the number of incoming links for each article
    incoming_link_counts = {}

    for links in link_graph.values():

        for link in links:

            incoming_link_counts[link] = (
                incoming_link_counts.get(link, 0) + 1
            )

    # Add incoming link counts to the collected documents
    for document in documents:

        # The link graph stores URLs, so look the article up by its URL
        # (looking it up by article ID always returned 0)
        document["incoming_links"] = incoming_link_counts.get(
            document["url"], 0
        )

    # Return the complete document collection
    return documents


if __name__ == "__main__":

    # Crawl the virtual website
    documents = crawl_website()

    # Display the collection information
    print(f"\nCollected {len(documents)} articles.\n")

    # Display the metadata for each collected article
    for document in documents:

        print("Title:", document["title"])
        print("Document ID:", document["id"])
        print("Citation count:", document["citation_count"])
        print("Publication year:", document["publication_date"])
        print("Publication type:", document["publication_type"])
        print("Peer reviewed:", document["peer_reviewed"])
        print("Publisher:", document["publisher"])
        print("-" * 60)