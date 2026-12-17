
from src.ingestion.pipeline import process_directory
from src.vectorstore.chroma_store import ChromaVectorStore

from src.retrieval.dense_retriever import DenseRetriever
from src.retrieval.bm25_retriever import BM25DocumentRetriever
from src.retrieval.hybrid_retriever import HybridRetriever
from src.retrieval.reranker import DocumentReranker

from src.generation.answer_generator import AnswerGenerator

from src.evaluation.dataset import load_evaluation_dataset
from src.evaluation.evaluator import RAGEvaluator


def main():

    print("\n======================================")
    print("RAG SYSTEM EVALUATION")
    print("======================================")

    # 1. Load and process documents
    print("\nLoading documents...")

    chunks = process_directory()

    if not chunks:
        print("No documents found.")
        return

    # 2. Initialize vector store
    print("\nInitializing ChromaDB...")

    vector_store = ChromaVectorStore()

    vector_store.add_documents(chunks)

    stored_documents = vector_store.get_all_documents()

    print("Total stored documents:", len(stored_documents))

    # 3. Initialize retrievers
    print("\nInitializing retrievers...")

    dense_retriever = DenseRetriever(
        vector_store=vector_store,
        top_k=10
    )

    bm25_retriever = BM25DocumentRetriever(
        documents=stored_documents,
        top_k=10
    )

    hybrid_retriever = HybridRetriever(
        dense_retriever=dense_retriever,
        bm25_retriever=bm25_retriever,
        rrf_k=60,
        top_k=10
    )

    # 4. Initialize reranker
    reranker = DocumentReranker(top_k=4)

    # 5. Initialize answer generator
    answer_generator = AnswerGenerator()

    # 6. Load evaluation dataset
    print("\nLoading evaluation dataset...")

    evaluation_dataset = load_evaluation_dataset()

    print("Evaluation questions:", len(evaluation_dataset))

    # 7. Initialize evaluator
    evaluator = RAGEvaluator(
        hybrid_retriever=hybrid_retriever,
        reranker=reranker,
        answer_generator=answer_generator,
        retrieval_k=4,
        final_k=4
    )

    # 8. Run evaluation
    print("\nRunning RAG evaluation...")

    results = evaluator.evaluate_dataset(evaluation_dataset)

    # 9. Generate evaluation report
    report = evaluator.build_report(
        results,
        save_path="reports/rag_evaluation_report.json"
    )

    # 10. Print individual question results
    print("\n======================================")
    print("INDIVIDUAL EVALUATION RESULTS")
    print("======================================")

    for index, result in enumerate(results, start=1):

        print(f"\nQuestion {index}:")
        print(result["question"])

        print("\nGenerated Answer:")
        print(result["generated_answer"])

        print("\nRetrieval Metrics:")

        for key, value in result["retrieval_metrics"].items():
            print(f"{key}: {value}")

        print("\nAnswer Metrics:")

        for key, value in result["answer_metrics"].items():
            print(f"{key}: {value}")

        print("\nLLM Judge Metrics:")

        for key, value in result["judge_metrics"].items():
            print(f"{key}: {value}")

    # 11. Print aggregate metrics
    print("\n======================================")
    print("AGGREGATE EVALUATION RESULTS")
    print("======================================")

    print("\nAverage Retrieval Metrics:")

    for key, value in report["average_retrieval_metrics"].items():
        print(f"{key}: {value}")

    print("\nAverage Answer Metrics:")

    for key, value in report["average_answer_metrics"].items():
        print(f"{key}: {value}")

    # ADD YOUR LLM JUDGE METRICS HERE
    print("\nLLM Judge metrics:")

    for key, value in report["average_judge_metrics"].items():
        print(f"{key}: {value}")

    print("\n======================================")
    print("EVALUATION COMPLETED")
    print("======================================")

    print("\nReport saved to: reports/rag_evaluation_report.json")


if __name__ == "__main__":
    main()
