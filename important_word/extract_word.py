import json
import spacy
from keybert import KeyBERT

# Load models once (important for performance)
kw_model = KeyBERT("all-MiniLM-L6-v2")
nlp = spacy.load("en_core_web_sm")


def load_text_from_json(json_path):
    with open(json_path, "r", encoding="utf-8") as f:
        word_data = json.load(f)

    text = " ".join([item["word"].strip() for item in word_data])
    return text


def extract_keywords_from_json(json_path, top_n=5):

    text = load_text_from_json(json_path)

    if not text.strip():
        return []

    # Step 1: Get BERT keywords
    keywords = kw_model.extract_keywords(
        text,
        keyphrase_ngram_range=(1, 1),
        stop_words="english",
        top_n=top_n
    )

    # Step 2: Keep only nouns using spaCy
    noun_keywords = []

    for word, score in keywords:
        doc = nlp(word)
        for token in doc:
            if token.pos_ in ["NOUN", "PROPN"]:
                noun_keywords.append(token.lemma_)

    return noun_keywords
