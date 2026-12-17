
from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.ingestion.document_loader import load_document
from src.ingestion.text_cleaner import clean_text

from src.chunking.pdf_heading_detector import detect_headings
from src.chunking.structure_aware_chunker import (
    split_by_structure,
    chunk_pdf_blocks,
)
from src.chunking.semantic_chunker import SemanticChunker
from src.chunking.contextual_enricher import enrich_chunks

from src.utils.config import (
    DOCUMENTS_DIR,
    EMBEDDING_MODEL,
)


def process_document(file_path: str, semantic_chunker=None):

    path = Path(file_path)

    print(f"\nProcessing document: {path.name}")

    # Step 1: Load document
    documents = load_document(str(path))

    # Step 2: Clean text while preserving paragraph boundaries
    cleaned_documents = []

    for document in documents:

        cleaned_document = Document(
            page_content=clean_text(document.page_content),
            metadata=document.metadata.copy(),
        )

        if cleaned_document.page_content:
            cleaned_documents.append(cleaned_document)

    # Step 3: Apply format-specific structure chunking
    if path.suffix.lower() == ".pdf":

        detected_blocks = detect_headings(
            cleaned_documents
        )

        structured_chunks = chunk_pdf_blocks(
            detected_blocks
        )

    elif path.suffix.lower() == ".txt":

        structured_chunks = split_by_structure(
            cleaned_documents
        )

    else:

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=700,
            chunk_overlap=100,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

        structured_chunks = splitter.split_documents(
            cleaned_documents
        )

    print("Structure-aware chunks:", len(structured_chunks))

    # Step 4: Apply semantic chunking
    if semantic_chunker is None:
        semantic_chunker = SemanticChunker(
            model_name=EMBEDDING_MODEL,
            similarity_threshold=0.55,
            max_chunk_chars=1200,
        )

    semantic_chunks = semantic_chunker.split_documents(
        structured_chunks
    )

    print("Semantic chunks:", len(semantic_chunks))

    # Step 5: Add contextual metadata
    final_chunks = enrich_chunks(
        semantic_chunks
    )

    print("Final enriched chunks:", len(final_chunks))

    return final_chunks


def process_directory(directory=None):

    if directory is None:
        directory = DOCUMENTS_DIR

    directory = Path(directory)

    if not directory.exists():
        raise FileNotFoundError(
            f"Directory does not exist: {directory}"
        )

    files = [
        file_path
        for file_path in sorted(directory.iterdir())
        if file_path.is_file()
        and file_path.suffix.lower() in {".pdf", ".docx", ".txt"}
    ]

    if not files:
        print("No supported documents found.")
        return []

    # Load the embedding model once for all documents
    semantic_chunker = SemanticChunker(
        model_name=EMBEDDING_MODEL,
        similarity_threshold=0.55,
        max_chunk_chars=1200,
    )

    all_chunks = []

    for file_path in files:

        try:
            chunks = process_document(
                str(file_path),
                semantic_chunker=semantic_chunker,
            )

            all_chunks.extend(chunks)

        except Exception as error:
            print(
                f"Error processing {file_path.name}: {error}"
            )

    print("\n========== INGESTION SUMMARY ==========")
    print("Documents found:", len(files))
    print("Final chunks created:", len(all_chunks))
    print("=======================================")

    return all_chunks
