
import hashlib
import json

from langchain_core.documents import Document
from langchain_chroma import Chroma

from src.embeddings.embedding_model import get_embedding_model
from src.utils.config import CHROMA_DB_PATH, COLLECTION_NAME


class ChromaVectorStore:

    def __init__(
        self,
        persist_directory=None,
        collection_name=None
    ):

        # Use the original configuration by default.
        self.persist_directory = (
            persist_directory
            if persist_directory is not None
            else CHROMA_DB_PATH
        )

        self.collection_name = (
            collection_name
            if collection_name is not None
            else COLLECTION_NAME
        )

        self.persist_directory = str(self.persist_directory)

        self.embedding_model = get_embedding_model()

        self.vectorstore = Chroma(
            collection_name=self.collection_name,
            embedding_function=self.embedding_model,
            persist_directory=self.persist_directory,
            collection_metadata={"hnsw:space": "cosine"}
        )

    @staticmethod
    def generate_document_id(document):

        unique_content = (
            str(document.metadata.get("source", ""))
            + str(document.metadata.get("section", ""))
            + document.page_content
        )

        return hashlib.sha256(
            unique_content.encode("utf-8")
        ).hexdigest()

    @staticmethod
    def sanitize_metadata(metadata):

        sanitized = {}

        for key, value in metadata.items():

            if value is None:
                continue

            if isinstance(value, (str, int, float, bool)):
                sanitized[key] = value

            elif isinstance(value, (list, dict, tuple)):
                sanitized[key] = json.dumps(
                    value,
                    ensure_ascii=False
                )

            else:
                sanitized[key] = str(value)

        return sanitized

    def add_documents(self, documents):

        if not documents:
            print("No documents available for storage.")
            return 0

        ids = [
            self.generate_document_id(document)
            for document in documents
        ]

        for document in documents:
            document.metadata = self.sanitize_metadata(
                document.metadata
            )

        self.vectorstore.add_documents(
            documents=documents,
            ids=ids
        )

        print(
            f"Successfully stored {len(documents)} chunks."
        )

        return len(documents)

    def similarity_search(self, query: str, k: int = 4):

        return self.vectorstore.similarity_search(
            query=query,
            k=k
        )

    def similarity_search_with_score(
        self,
        query: str,
        k: int = 4
    ):

        return self.vectorstore.similarity_search_with_score(
            query=query,
            k=k
        )

    def get_all_documents(self):

        result = self.vectorstore.get(
            include=["documents", "metadatas"]
        )

        documents = []

        for content, metadata in zip(
            result["documents"],
            result["metadatas"]
        ):

            documents.append(
                Document(
                    page_content=content,
                    metadata=metadata or {}
                )
            )

        return documents

    def get_collection_count(self):

        return self.vectorstore._collection.count()
