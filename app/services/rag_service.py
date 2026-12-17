
from pathlib import Path

from src.ingestion.pipeline import (
    process_document,
    process_directory,
)

from src.utils.config import DOCUMENTS_DIR

from src.vectorstore.chroma_store import ChromaVectorStore

from src.retrieval.dense_retriever import DenseRetriever
from src.retrieval.bm25_retriever import BM25DocumentRetriever
from src.retrieval.hybrid_retriever import HybridRetriever
from src.retrieval.reranker import DocumentReranker

from src.generation.answer_generator import AnswerGenerator


class RAGService:

    def __init__(self):

        print("Initializing RAG Service...")

        self.vector_store = ChromaVectorStore()

        self.reranker = DocumentReranker(top_k=4)

        self.answer_generator = AnswerGenerator()

        self.refresh_retrievers()

        print("RAG Service initialized successfully.")

    # --------------------------------------------------
    # REFRESH RETRIEVERS
    # --------------------------------------------------

    def refresh_retrievers(self):

        stored_documents = self.vector_store.get_all_documents()

        self.dense_retriever = DenseRetriever(
            vector_store=self.vector_store,
            top_k=10
        )

        self.bm25_retriever = BM25DocumentRetriever(
            documents=stored_documents,
            top_k=10
        )

        self.hybrid_retriever = HybridRetriever(
            dense_retriever=self.dense_retriever,
            bm25_retriever=self.bm25_retriever,
            rrf_k=60,
            top_k=10
        )

        print(
            f"Retrievers refreshed. "
            f"Stored documents: {len(stored_documents)}"
        )

    # --------------------------------------------------
    # INGEST A SINGLE DOCUMENT
    # --------------------------------------------------

    def ingest_document(self, file_path: str):

        path = Path(file_path).resolve()
        documents_directory = Path(DOCUMENTS_DIR).resolve()

        # Ensure the document belongs to the documents directory.
        if path.parent != documents_directory:
            raise ValueError(
                "Document must be inside the documents directory."
            )

        if not path.exists() or not path.is_file():
            raise FileNotFoundError(
                f"Document not found: {path.name}"
            )

        if path.suffix.lower() not in {".pdf", ".docx", ".txt"}:
            raise ValueError(
                "Only PDF, DOCX and TXT files are supported."
            )

        print(
            f"\nStarting automatic ingestion: {path.name}"
        )

        # Process only the newly uploaded document.
        chunks = process_document(str(path))

        if not chunks:

            return {
                "message": "No chunks were generated from the document.",
                "file_name": path.name,
                "documents_processed": 0,
                "chunks_created": 0,
                "status": "no_content"
            }

        # Store generated chunks in ChromaDB.
        stored_count = self.vector_store.add_documents(chunks)

        # Refresh retrievers so the new document is searchable.
        self.refresh_retrievers()

        print(
            f"Successfully ingested {path.name}"
        )

        return {
            "message": "Document uploaded and indexed successfully.",
            "file_name": path.name,
            "documents_processed": 1,
            "chunks_created": stored_count,
            "status": "indexed"
        }

    # --------------------------------------------------
    # BULK INGESTION
    # --------------------------------------------------

    def ingest_documents(self):

        chunks = process_directory(DOCUMENTS_DIR)

        if not chunks:

            return {
                "message": "No chunks generated.",
                "documents_processed": 0,
                "chunks_created": 0
            }

        self.vector_store.add_documents(chunks)

        self.refresh_retrievers()

        return {
            "message": "Bulk document ingestion completed.",
            "documents_processed": len({
                str(chunk.metadata.get("file_name", "Unknown"))
                for chunk in chunks
            }),
            "chunks_created": len(chunks)
        }

    # --------------------------------------------------
    # QUESTION ANSWERING
    # --------------------------------------------------

    def ask_question(self, question: str):

        if self.vector_store.get_collection_count() == 0:

            return {
                "answer": (
                    "No documents are available. "
                    "Please upload and ingest documents first."
                ),
                "sources": []
            }

        hybrid_results = self.hybrid_retriever.retrieve(
            question
        )

        reranked_results = self.reranker.rerank(
            query=question,
            documents=hybrid_results
        )

        return self.answer_generator.generate_answer(
            question=question,
            ranked_results=reranked_results
        )

    # --------------------------------------------------
    # LIST INDEXED DOCUMENTS
    # --------------------------------------------------

    def list_documents(self):

        documents = self.vector_store.get_all_documents()

        files = {}

        for document in documents:

            file_name = document.metadata.get(
                "file_name",
                "Unknown"
            )

            files[file_name] = files.get(file_name, 0) + 1

        return [
            {
                "file_name": file_name,
                "chunks": count
            }
            for file_name, count in files.items()
        ]

    # --------------------------------------------------
    # LIST UPLOADED DOCUMENTS
    # --------------------------------------------------

    def list_uploaded_files(self):

        return [
            {
                "file_name": path.name,
                "file_type": path.suffix.lower()
            }
            for path in sorted(DOCUMENTS_DIR.iterdir())
            if path.is_file()
            and path.suffix.lower() in {".pdf", ".docx", ".txt"}
        ]
