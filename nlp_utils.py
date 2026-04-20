import re

STOPWORDS = frozenset({
    "a", "an", "the", "and", "or", "but", "is", "are", "was", "were",
    "in", "on", "at", "to", "for", "of", "with", "by", "from", "as",
    "into", "through", "during", "before", "after", "it", "its",
    "this", "that", "these", "those", "be", "been", "being", "have",
    "has", "had", "do", "does", "did", "will", "would", "shall",
    "should", "may", "might", "must", "can", "could", "not", "no",
    "so", "if", "then", "than", "too", "very", "just", "about",
    "up", "out", "all", "each", "every", "both", "few", "more",
    "most", "other", "some", "such", "only", "own", "same",
})

_WORD_PATTERN = re.compile(r"[a-zA-Z]{2,}")


def extract_keywords(text: str) -> list[str]:
    words = _WORD_PATTERN.findall(text.lower())
    seen: set[str] = set()
    keywords: list[str] = []
    for word in words:
        if word not in STOPWORDS and word not in seen:
            seen.add(word)
            keywords.append(word)
    return keywords
