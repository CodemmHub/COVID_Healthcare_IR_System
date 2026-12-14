import re
import nltk

from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize


# Download required NLTK resources if they are missing
nltk_resources = {
    "tokenizers/punkt": "punkt",
    "tokenizers/punkt_tab": "punkt_tab",
    "corpora/stopwords": "stopwords"
}

# Check whether the required NLTK resources are available
for resource_path, resource_name in nltk_resources.items():

    try:
        # Check whether the resource already exists
        nltk.data.find(resource_path)

    except LookupError:
        # Download the resource if it is missing
        nltk.download(resource_name, quiet=True)


def preprocess_web_text(text):

    # Step 1: Convert text to lowercase
    text = text.lower()

    # Step 2: Remove punctuation but preserve numbers
    text = re.sub(r'[^a-z0-9\s]', '', text)

    # Step 3: Tokenize the text
    tokens = word_tokenize(text)

    # Step 4: Remove English stop words
    stop_words = set(stopwords.words('english'))

    tokens = [
        word for word in tokens
        if word not in stop_words
    ]

    # Return the cleaned and processed tokens
    return tokens