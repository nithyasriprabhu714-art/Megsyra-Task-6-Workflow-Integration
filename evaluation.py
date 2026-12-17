

import re


STOP_WORDS = {
    "the", "is", "are", "was", "were", "a", "an",
    "and", "or", "of", "to", "in", "on", "for",
    "with", "that", "this", "it", "as", "by",
    "from", "be", "has", "have", "had", "at",
    "which", "what", "when", "where", "who",
    "how", "why", "their", "they", "them",
    "document", "according", "provided", "information"
}


def extract_keywords(text):
    """Extract meaningful words from text."""

    words = re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())

    return {
        word for word in words
        if word not in STOP_WORDS and len(word) > 2
    }


def evaluate_response(answer, source_text, expected_keywords=None):
    """
    Evaluate an AI response using keyword-based checks.

    This is a basic evaluation framework, not a
    guaranteed semantic or hallucination detector.
    """

    if not answer or not answer.strip():
        return {
            "status": "Failed",
            "relevance_score": 0,
            "grounding_score": 0,
            "keyword_coverage": 0,
            "warnings": ["The AI response is empty."]
        }

    if not source_text or not source_text.strip():
        return {
            "status": "Failed",
            "relevance_score": None,
            "grounding_score": None,
            "keyword_coverage": None,
            "warnings": [
                "Source text is empty. Grounding cannot be evaluated."
            ]
        }

    answer_keywords = extract_keywords(answer)
    source_keywords = extract_keywords(source_text)

    # Grounding: percentage of answer keywords
    # that also appear in the source.
    if answer_keywords:
        supported = answer_keywords.intersection(source_keywords)

        grounding_score = round(
            len(supported) / len(answer_keywords) * 100, 2
        )
    else:
        grounding_score = 0

    # Expected keyword coverage
    if expected_keywords:
        expected = extract_keywords(" ".join(expected_keywords))
        matched = answer_keywords.intersection(expected)

        keyword_coverage = round(
            len(matched) / len(expected) * 100, 2
        ) if expected else 0

        relevance_score = keyword_coverage
    else:
        keyword_coverage = None
        relevance_score = None

    warnings = []

    if grounding_score < 50:
        warnings.append(
            "Low keyword overlap with the source. Review the answer."
        )

    if expected_keywords and relevance_score < 50:
        warnings.append(
            "The response may not cover the expected keywords."
        )

    if not warnings:
        warnings.append(
            "No major issues detected by keyword-based checks."
        )

    return {
        "status": "Evaluation completed",
        "relevance_score": relevance_score,
        "grounding_score": grounding_score,
        "keyword_coverage": keyword_coverage,
        "warnings": warnings
    }


def run_evaluation_tests(test_cases):
    """Run evaluation on multiple test cases."""

    results = []

    for index, test in enumerate(test_cases, start=1):
        result = evaluate_response(
            answer=test["answer"],
            source_text=test["source"],
            expected_keywords=test.get("expected_keywords")
        )

        results.append({
            "test_case": index,
            "evaluation": result
        })

    return results
