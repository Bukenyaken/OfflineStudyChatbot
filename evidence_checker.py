import re


def clean_text(text):
    text = text.lower()
    words = re.findall(r"\b[a-z0-9]+\b", text)

    stop_words = {
        "the", "is", "a", "an", "of", "to",
        "and", "in", "for", "on", "with",
        "what", "how", "why", "are", "was",
        "were", "it", "this", "that", "as",
        "by", "from", "can", "be"
    }

    return set(
        word for word in words
        if word not in stop_words
    )


def check_evidence(answer, passages, threshold=0.20):
    answer_words = clean_text(answer)

    if not answer_words:
        return {
            "supported": False,
            "score": 0.0,
            "message": "No meaningful answer content to check."
        }

    evidence_words = set()

    for passage in passages:
        evidence_words.update(clean_text(passage))

    if not evidence_words:
        return {
            "supported": False,
            "score": 0.0,
            "message": "No supporting evidence was retrieved."
        }

    overlap = answer_words.intersection(evidence_words)

    score = len(overlap) / len(answer_words)

    supported = score >= threshold

    if supported:
        message = "The answer has sufficient lexical overlap with the retrieved evidence."
    else:
        message = "The answer may contain information not supported by the retrieved evidence."

    return {
        "supported": supported,
        "score": round(score, 3),
        "message": message
    }