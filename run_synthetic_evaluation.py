from pathlib import Path

from src.ingestion.pipeline import process_directory
from src.vectorstore.chroma_store import ChromaVectorStore
from src.retrieval.dense_retriever import DenseRetriever
from src.retrieval.bm25_retriever import BM25DocumentRetriever
from src.retrieval.hybrid_retriever import HybridRetriever
from src.retrieval.reranker import DocumentReranker
from src.generation.answer_generator import AnswerGenerator
from src.evaluation.dataset import load_evaluation_dataset
from src.evaluation.evaluator import RAGEvaluator

ROOT = Path(__file__).resolve().parent
SYNTHETIC_DOCS = ROOT / "data" / "synthetic_documents"
SYNTHETIC_DATASET = ROOT / "data" / "evaluation" / "synthetic_test_dataset.json"
SYNTHETIC_DB = ROOT / "data" / "synthetic_chroma_db"
SYNTHETIC_COLLECTION = "technova_synthetic_eval"


def main():
    print("\n=== SYNTHETIC RAG EVALUATION ===")
    chunks = process_directory(SYNTHETIC_DOCS)
    if not chunks:
        raise RuntimeError(f"No documents found in {SYNTHETIC_DOCS}")

    store = ChromaVectorStore(
        persist_directory=SYNTHETIC_DB,
        collection_name=SYNTHETIC_COLLECTION,
    )
    store.add_documents(chunks)
    documents = store.get_all_documents()

    dense = DenseRetriever(vector_store=store, top_k=10)
    bm25 = BM25DocumentRetriever(documents=documents, top_k=10)
    hybrid = HybridRetriever(
        dense_retriever=dense,
        bm25_retriever=bm25,
        rrf_k=60,
        top_k=10,
    )
    reranker = DocumentReranker(top_k=4)
    generator = AnswerGenerator()
    dataset = load_evaluation_dataset(SYNTHETIC_DATASET)

    evaluator = RAGEvaluator(
        hybrid_retriever=hybrid,
        reranker=reranker,
        answer_generator=generator,
        retrieval_k=4,
        final_k=4,
    )
    results = evaluator.evaluate_dataset(dataset)
    report_path = ROOT / "reports" / "synthetic_rag_evaluation_report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report = evaluator.build_report(results, save_path=str(report_path))

    print("\n=== SYNTHETIC EVALUATION SUMMARY ===")
    print("Questions:", len(results))
    print("Retrieval:", report.get("average_retrieval_metrics"))
    print("Answer:", report.get("average_answer_metrics"))
    print("LLM Judge:", report.get("average_judge_metrics"))
    print("Report:", report_path)


if __name__ == "__main__":
    main()
