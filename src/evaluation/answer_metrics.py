import re


def tokenize(text):

    return set(
        re.findall(
            r"\b[a-zA-Z0-9]+\b",
            str(text).lower()
        )
    )


def answer_token_precision(predicted, expected):

    predicted_tokens = tokenize(predicted)
    expected_tokens = tokenize(expected)

    if not predicted_tokens:
        return 0.0

    overlap = predicted_tokens & expected_tokens

    return len(overlap) / len(predicted_tokens)


def answer_token_recall(predicted, expected):

    predicted_tokens = tokenize(predicted)
    expected_tokens = tokenize(expected)

    if not expected_tokens:
        return 0.0

    overlap = predicted_tokens & expected_tokens

    return len(overlap) / len(expected_tokens)


def answer_token_f1(predicted, expected):

    precision = answer_token_precision(
        predicted,
        expected
    )

    recall = answer_token_recall(
        predicted,
        expected
    )

    if precision + recall == 0:
        return 0.0

    return (
        2 * precision * recall
    ) / (
        precision + recall
    )


def extract_citations(answer):

    return set(
        re.findall(
            r"\[(S\d+)\]",
            str(answer)
        )
    )
import re


def extract_citations(answer):

    return set(
        re.findall(
            r"\bS\d+\b",
            str(answer)
        )
    )



def calculate_citation_metrics(answer, sources):

    cited_ids = extract_citations(answer)

    available_ids = {
        source["source_id"]
        for source in sources
    }

    valid_citations = cited_ids & available_ids
    invalid_citations = cited_ids - available_ids

    citation_precision = (
        len(valid_citations) / len(cited_ids)
        if cited_ids else 0.0
    )

    return {
        "citation_count": len(cited_ids),
        "valid_citation_count": len(valid_citations),
        "invalid_citations": sorted(invalid_citations),
        "citation_precision": round(
            citation_precision,
            4
        ),
    }


def calculate_answer_metrics(
    predicted_answer,
    expected_answer,
    sources
):

    citation_metrics = calculate_citation_metrics(
        predicted_answer,
        sources
    )

    return {
        "answer_token_precision": round(
            answer_token_precision(
                predicted_answer,
                expected_answer
            ),
            4
        ),

        "answer_token_recall": round(
            answer_token_recall(
                predicted_answer,
                expected_answer
            ),
            4
        ),

        "answer_token_f1": round(
            answer_token_f1(
                predicted_answer,
                expected_answer
            ),
            4
        ),

        **citation_metrics,
    }