
from langchain_core.documents import Document


def enrich_chunks(documents):

    enriched_documents = []

    for document in documents:

        metadata = document.metadata

        document_title = metadata.get(
            "document_title",
            metadata.get("file_name", "Unknown Document")
        )

        section = metadata.get(
            "section",
            "General"
        )

        source = metadata.get(
            "source",
            metadata.get("file_name", "Unknown Source")
        )

        context = (
            f"Document: {document_title}\n"
            f"Section: {section}\n"
            f"Source: {source}"
        )

        enriched_content = (
            f"{context}\n\n"
            f"{document.page_content}"
        )

        enriched_document = Document(
            page_content=enriched_content,
            metadata={
                **metadata,
                "contextualized": True,
            }
        )

        enriched_documents.append(
            enriched_document
        )

    return enriched_documents
