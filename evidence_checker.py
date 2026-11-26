import re


STOP_WORDS = {
    "the", "is", "a", "an", "of", "to",
    "and", "in", "for", "on", "with",
    "what", "how", "why", "are", "was",
    "were", "it", "this", "that", "as",
    "by", "from", "can", "be", "which",
    "their", "they", "these", "those"
}


def clean_text(text):
    """Convert text into meaningful lowercase words."""

    words = re.findall(r"\b[a-z0-9]+\b", text.lower())

    return {
        word for word in words
        if word not in STOP_WORDS
    }


def split_sentences(text):
    """Separate an answer into individual sentences."""

    sentences = re.split(
        r"(?<=[.!?])\s+",
        text.strip()
    )

    return [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]


def check_evidence(answer, passages, threshold=0.30):
    """
    Efficiently compare answer sentences with retrieved passages.

    This is a lexical overlap heuristic, not a
    semantic entailment model.
    """

    sentences = split_sentences(answer)

    if not sentences:

        return {
            "supported": False,
            "score": 0.0,
            "message": "No answer sentences were available to check.",
            "sentence_results": []
        }

    if not passages:

        return {
            "supported": False,
            "score": 0.0,
            "message": "No supporting passages were retrieved.",
            "sentence_results": []
        }

    # Clean each passage only once
    cleaned_passages = [
        clean_text(passage)
        for passage in passages
    ]

    sentence_results = []

    for sentence in sentences:

        sentence_words = clean_text(sentence)

        if not sentence_words:
            continue

        best_score = 0.0

        # Compare sentence against prepared passages
        for passage_words in cleaned_passages:

            if not passage_words:
                continue

            overlap = sentence_words.intersection(
                passage_words
            )

            score = len(overlap) / len(sentence_words)

            if score > best_score:
                best_score = score

        sentence_supported = best_score >= threshold

        sentence_results.append({
            "sentence": sentence,
            "score": round(best_score, 3),
            "supported": sentence_supported
        })

    if not sentence_results:

        return {
            "supported": False,
            "score": 0.0,
            "message": "No meaningful answer content was available to check.",
            "sentence_results": []
        }

    supported_count = sum(
        result["supported"]
        for result in sentence_results
    )

    overall_score = sum(
        result["score"]
        for result in sentence_results
    ) / len(sentence_results)

    overall_supported = (
        supported_count == len(sentence_results)
    )

    if overall_supported:

        message = (
            "All checked answer sentences have sufficient "
            "lexical overlap with at least one retrieved passage."
        )

    else:

        message = (
            "One or more answer sentences lack sufficient "
            "lexical overlap with the retrieved evidence."
        )

    return {
        "supported": overall_supported,
        "score": round(overall_score, 3),
        "message": message,
        "sentence_results": sentence_results
    }