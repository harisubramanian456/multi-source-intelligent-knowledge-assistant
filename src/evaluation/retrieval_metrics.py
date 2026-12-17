
import os


# ============================================================
# SOURCE NORMALIZATION
# ============================================================

def normalize_source(source):
    """
    Normalize document source names.

    Example:
        D:\\documents\\company_policy.txt
        -> company_policy.txt
    """

    if not source:
        return ""

    source = str(source).replace("\\", "/").strip()

    return os.path.basename(source).lower()


def get_document_source(document):
    """
    Extract source filename from document metadata.
    """

    metadata = document.metadata

    return normalize_source(
        metadata.get("file_name")
        or metadata.get("source")
        or ""
    )


# ============================================================
# CHUNK IDENTIFICATION
# ============================================================

def get_chunk_id(document):
    """
    Extract a unique chunk ID from document metadata.

    Supports common metadata keys.
    """

    metadata = document.metadata

    chunk_id = (
        metadata.get("chunk_id")
        or metadata.get("id")
        or metadata.get("document_id")
    )

    return str(chunk_id) if chunk_id is not None else None


# ============================================================
# SOURCE-LEVEL RETRIEVAL METRICS
# ============================================================

def precision_at_k(retrieved_documents, relevant_sources, k=4):
    """
    Calculate source-level Precision@K.

    Measures the proportion of retrieved chunks
    belonging to expected source documents.
    """

    if k <= 0:
        return 0.0

    relevant = {
        normalize_source(source)
        for source in relevant_sources
    }

    retrieved = retrieved_documents[:k]

    if not retrieved:
        return 0.0

    relevant_count = sum(
        1
        for document in retrieved
        if get_document_source(document) in relevant
    )

    return relevant_count / len(retrieved)


def recall_at_k(retrieved_documents, relevant_sources, k=4):
    """
    Calculate source-level Recall@K.

    Measures how many expected source documents
    appear in the retrieved results.
    """

    if k <= 0:
        return 0.0

    relevant = {
        normalize_source(source)
        for source in relevant_sources
        if normalize_source(source)
    }

    if not relevant:
        return 0.0

    retrieved = retrieved_documents[:k]

    retrieved_relevant = {
        get_document_source(document)
        for document in retrieved
    }

    return len(retrieved_relevant & relevant) / len(relevant)


def reciprocal_rank(retrieved_documents, relevant_sources):
    """
    Calculate source-level Mean Reciprocal Rank.

    Returns the reciprocal rank of the first
    retrieved chunk from an expected source.
    """

    relevant = {
        normalize_source(source)
        for source in relevant_sources
        if normalize_source(source)
    }

    for rank, document in enumerate(retrieved_documents, start=1):

        if get_document_source(document) in relevant:
            return 1.0 / rank

    return 0.0


# ============================================================
# CHUNK-LEVEL RETRIEVAL METRICS
# ============================================================

def chunk_precision_at_k(
    retrieved_documents,
    relevant_chunk_ids,
    k=4
):
    """
    Calculate chunk-level Precision@K.

    Requires manually labelled relevant chunk IDs.
    """

    if k <= 0:
        return 0.0

    relevant = {
        str(chunk_id)
        for chunk_id in relevant_chunk_ids
    }

    retrieved = retrieved_documents[:k]

    if not retrieved:
        return 0.0

    relevant_count = sum(
        1
        for document in retrieved
        if get_chunk_id(document) in relevant
    )

    return relevant_count / len(retrieved)


def chunk_recall_at_k(
    retrieved_documents,
    relevant_chunk_ids,
    k=4
):
    """
    Calculate chunk-level Recall@K.

    Measures the proportion of expected relevant
    chunks retrieved in the top K results.
    """

    relevant = {
        str(chunk_id)
        for chunk_id in relevant_chunk_ids
    }

    if not relevant:
        return 0.0

    retrieved = retrieved_documents[:k]

    retrieved_ids = {
        get_chunk_id(document)
        for document in retrieved
    }

    return len(retrieved_ids & relevant) / len(relevant)


def chunk_reciprocal_rank(
    retrieved_documents,
    relevant_chunk_ids
):
    """
    Calculate chunk-level Reciprocal Rank.
    """

    relevant = {
        str(chunk_id)
        for chunk_id in relevant_chunk_ids
    }

    for rank, document in enumerate(retrieved_documents, start=1):

        if get_chunk_id(document) in relevant:
            return 1.0 / rank

    return 0.0


# ============================================================
# METRIC AGGREGATION
# ============================================================

def calculate_retrieval_metrics(
    retrieved_documents,
    relevant_sources,
    k=4,
    relevant_chunk_ids=None
):
    """
    Calculate source-level retrieval metrics.

    If relevant_chunk_ids are provided,
    also calculate chunk-level metrics.
    """

    metrics = {
        f"source_precision_at_{k}": round(
            precision_at_k(
                retrieved_documents,
                relevant_sources,
                k
            ),
            4
        ),

        f"source_recall_at_{k}": round(
            recall_at_k(
                retrieved_documents,
                relevant_sources,
                k
            ),
            4
        ),

        "source_mrr": round(
            reciprocal_rank(
                retrieved_documents,
                relevant_sources
            ),
            4
        ),
    }

    if relevant_chunk_ids is not None:

        metrics.update({

            f"chunk_precision_at_{k}": round(
                chunk_precision_at_k(
                    retrieved_documents,
                    relevant_chunk_ids,
                    k
                ),
                4
            ),

            f"chunk_recall_at_{k}": round(
                chunk_recall_at_k(
                    retrieved_documents,
                    relevant_chunk_ids,
                    k
                ),
                4
            ),

            "chunk_mrr": round(
                chunk_reciprocal_rank(
                    retrieved_documents,
                    relevant_chunk_ids
                ),
                4
            ),

        })

    return metrics
