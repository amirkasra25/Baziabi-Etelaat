import json
import re
import sys
import unicodedata

from nltk.stem import PorterStemmer


sys.stdout.reconfigure(encoding="utf-8")


TEXTS = {
    "text1": "Friends, Romans, countrymen, lend me your ears;",
    "text2": (
        "John's new U.S.A. laptop is a state-of-the-art device. "
        "The price is high, but the quality is amazing!"
    ),
    "text3": (
        "The authorization for this authorized project is pending. "
        "He authorizes the payments regularly."
    ),
}



GOLD = {
    "text1": ["friend", "roman", "countrymen", "lend", "ear"],
    "text2": [
        "john", "new", "usa", "laptop", "state-of-the-art",
        "devic", "price", "high", "qualiti", "amaz",
    ],
    "text3": [
        "author", "author", "project", "pend", "author",
        "payment", "regularli",
    ],
}



STOP_WORDS = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an",
    "and", "any", "are", "as", "at", "be", "been", "before", "being",
    "below", "between", "both", "but", "by", "can", "could", "did", "do",
    "does", "doing", "done", "down", "during", "each", "few", "for", "from",
    "further", "had", "has", "have", "having", "he", "her", "here", "hers",
    "herself", "him", "himself", "his", "how", "i", "if", "in", "into",
    "is", "it", "its", "itself", "just", "may", "me", "might", "more",
    "most", "must", "my", "myself", "no", "nor", "not", "now", "of", "off",
    "on", "once", "only", "or", "other", "our", "ours", "ourselves", "out",
    "over", "own", "same", "shall", "she", "should", "so", "some", "such",
    "than", "that", "the", "their", "theirs", "them", "themselves", "then",
    "there", "these", "they", "this", "those", "through", "to", "too",
    "under", "until", "up", "very", "was", "we", "were", "what", "when",
    "where", "which", "while", "who", "whom", "why", "will", "with",
    "would", "you", "your", "yours", "yourself", "yourselves",
}

stemmer = PorterStemmer()


TOKEN_RE = re.compile(
    r"(?:[A-Za-z]\.){2,}[A-Za-z]?"          
    r"|[A-Za-z0-9]+(?:[-'’][A-Za-z0-9]+)*"  
)



def clean_text(text):
    """Normalize accents, quotes and dashes; remove possessive 's."""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.replace("’", "'").replace("‘", "'")
    text = text.replace("–", "-").replace("—", " ")
    text = re.sub(r"['’]s\b", "", text, flags=re.IGNORECASE)
    return text


def tokenize(text):
    return TOKEN_RE.findall(clean_text(text))


def normalize(tokens):
    """Lowercase, remove dots inside abbreviations, remove apostrophes."""
    return [
        token.lower().replace(".", "").replace("'", "").replace("’", "")
        for token in tokens
    ]


def remove_stop_words(tokens):
    return [token for token in tokens if token not in STOP_WORDS]


def stem(tokens):
  
    return [token if "-" in token else stemmer.stem(token) for token in tokens]


def preprocess(text):
    tokens = tokenize(text)
    normalized = normalize(tokens)
    filtered = remove_stop_words(normalized)
    terms = stem(filtered)
    return tokens, normalized, filtered, terms



def naive_preprocess(text):
    """A deliberately simple tokenizer: split on everything except letters/digits."""
    text = clean_text(text)
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    filtered = [token for token in tokens if token not in STOP_WORDS]
    return [token if "-" in token else stemmer.stem(token) for token in filtered]



def evaluate(output, gold):
    output_set = set(output)
    gold_set = set(gold)
    common = output_set & gold_set

    precision = len(common) / len(output_set) if output_set else 0
    recall = len(common) / len(gold_set) if gold_set else 0
    return precision, recall, sorted(output_set - gold_set), sorted(gold_set - output_set)


def show(name, text, gold=None, baseline=False):
    tokens, normalized, filtered, terms = preprocess(text)

    print(f"\n=== {name} ===")
    print("tokens:      ", tokens)
    print("normalized:  ", normalized)
    print("stop removed:", filtered)
    print("terms:       ", terms)
    print("gold:        ", gold if gold else "-")

    if gold:
        precision, recall, extra, missing = evaluate(terms, gold)
        print(f"Precision = {precision:.4f}")
        print(f"Recall    = {recall:.4f}")
        print("extra:    ", extra)
        print("missing:  ", missing)

    if baseline:
        baseline_terms = naive_preprocess(text)
        print("baseline:    ", baseline_terms)
        if gold:
            precision, recall, extra, missing = evaluate(baseline_terms, gold)
            print(f"baseline P = {precision:.4f}  R = {recall:.4f}")
            print("baseline extra:  ", extra)
            print("baseline missing:", missing)

    return terms



def main():
    args = [arg for arg in sys.argv[1:] if not arg.startswith("--")]
    baseline = "--baseline" in sys.argv
    outputs = {}

    if args:

        with open(args[0], encoding="utf-8") as file:
            text = file.read()
        outputs["input"] = show("input", text, None, baseline)
    else:
        for name, text in TEXTS.items():
            outputs[name] = show(name, text, GOLD.get(name), baseline)

    with open("outputs.json", "w", encoding="utf-8") as file:
        json.dump(outputs, file, ensure_ascii=False, indent=2)

    print("\nSaved to outputs.json")


if __name__ == "__main__":
    main()
