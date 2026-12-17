
from pathlib import Path

from langchain_community.document_loaders import (
    Docx2txtLoader,
    TextLoader,
)

from src.ingestion.pdf_structure_extractor import (
    extract_pdf_structure,
)


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def load_document(file_path: str):

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Document not found: {file_path}")

    extension = path.suffix.lower()

    if extension == ".pdf":
        documents = extract_pdf_structure(str(path))

    elif extension == ".docx":
        loader = Docx2txtLoader(str(path))
        documents = loader.load()

    elif extension == ".txt":
        loader = TextLoader(
            str(path),
            encoding="utf-8",
            autodetect_encoding=True,
        )
        documents = loader.load()

    else:
        raise ValueError(
            f"Unsupported file format: {extension}. "
            f"Supported formats: {SUPPORTED_EXTENSIONS}"
        )

    for document in documents:
        document.metadata["file_name"] = path.name
        document.metadata["file_type"] = extension.lstrip(".")

    return documents


def load_documents_from_directory(directory: str):

    directory_path = Path(directory)

    if not directory_path.exists():
        raise FileNotFoundError(
            f"Directory not found: {directory}"
        )

    documents = []

    for file_path in sorted(directory_path.iterdir()):

        if (
            file_path.is_file()
            and file_path.suffix.lower() in SUPPORTED_EXTENSIONS
        ):
            try:
                loaded_documents = load_document(str(file_path))
                documents.extend(loaded_documents)

                print(
                    f"Loaded: {file_path.name} "
                    f"({len(loaded_documents)} document blocks)"
                )

            except Exception as error:
                print(f"Failed to load {file_path.name}: {error}")

    return documents
