
import json
from pathlib import Path

from src.evaluation.answer_metrics import (
    calculate_answer_metrics,
    calculate_citation_metrics
)

from src.evaluation.answer_judge import AnswerJudge


class RAGEvaluator:

    def __init__(
        self,
        hybrid_retriever,
        reranker,
        answer_generator,
        retrieval_k=4,
        final_k=4
    ):

        self.hybrid_retriever = hybrid_retriever
        self.reranker = reranker
        self.answer_generator = answer_generator

        self.retrieval_k = retrieval_k
        self.final_k = final_k

        self.answer_judge = AnswerJudge()

    # --------------------------------------------------
    # 1. Normalize source filenames
    # --------------------------------------------------

    @staticmethod
    def normalize_source(source):

        return Path(str(source)).name.lower()

    # --------------------------------------------------
    # 2. Retrieval evaluation
    # --------------------------------------------------

    def calculate_retrieval_metrics(
        self,
        retrieved_documents,
        relevant_sources
    ):

        relevant_sources = {
            self.normalize_source(source)
            for source in relevant_sources
        }

        retrieved_sources = [
            self.normalize_source(
                document.metadata.get(
                    "file_name",
                    document.metadata.get("source", "")
                )
            )
            for document in retrieved_documents
        ]

        top_k_sources = retrieved_sources[:self.retrieval_k]

        unique_retrieved_sources = set(top_k_sources)

        relevant_retrieved_sources = (
            unique_retrieved_sources & relevant_sources
        )

        relevant_count = len(relevant_retrieved_sources)

        precision = (
            relevant_count / len(unique_retrieved_sources)
            if unique_retrieved_sources
            else 0.0
        )

        recall = (
            relevant_count / len(relevant_sources)
            if relevant_sources
            else 0.0
        )

        # File-level MRR.
        seen_sources = set()
        unique_rank = 0
        reciprocal_rank = 0.0

        for source in retrieved_sources:

            if source in seen_sources:
                continue

            seen_sources.add(source)
            unique_rank += 1

            if source in relevant_sources:
                reciprocal_rank = 1 / unique_rank
                break

        return {
            f"precision_at_{self.retrieval_k}": round(
                precision, 4
            ),
            f"recall_at_{self.retrieval_k}": round(
                recall, 4
            ),
            "mrr": round(reciprocal_rank, 4)
        }

    # --------------------------------------------------
    # 3. Evaluate one question
    # --------------------------------------------------

    def evaluate_single_question(self, test_case):

        question = test_case["question"]
        expected_answer = test_case["expected_answer"]

        relevant_sources = test_case.get(
            "relevant_sources",
            []
        )

        # Step 1: Hybrid retrieval.
        hybrid_results = self.hybrid_retriever.retrieve(
            question
        )

        # Step 2: Retrieval metrics.
        retrieval_metrics = self.calculate_retrieval_metrics(
            hybrid_results,
            relevant_sources
        )

        # Step 3: Cross-encoder reranking.
        reranked_results = self.reranker.rerank(
            question,
            hybrid_results
        )

        final_results = reranked_results[:self.final_k]

        # Step 4: Generate answer.
        generated_result = self.answer_generator.generate_answer(
            question,
            final_results
        )

        generated_answer = generated_result["answer"]

        sources = generated_result.get(
            "sources",
            []
        )

        # Step 5: Answer metrics.
        answer_metrics = calculate_answer_metrics(
            generated_answer,
            expected_answer,
            sources
        )

        # Step 6: Citation metrics.
        citation_metrics = calculate_citation_metrics(
            generated_answer,
            sources
        )

        # Step 7: LLM-as-a-Judge.
        judge_metrics = self.answer_judge.evaluate(
            question=question,
            generated_answer=generated_answer,
            expected_answer=expected_answer,
            retrieved_documents=[
                result["document"]
                for result in final_results
            ]
        )

        return {
            "question": question,
            "expected_answer": expected_answer,
            "generated_answer": generated_answer,
            "retrieval_metrics": retrieval_metrics,

            "answer_metrics": {
                key: value
                for key, value in answer_metrics.items()
                if key.startswith("answer_token_")
            },

            "citation_metrics": citation_metrics,
            "judge_metrics": judge_metrics,
            "sources": sources
        }

    # --------------------------------------------------
    # 4. Evaluate complete dataset
    # --------------------------------------------------

    def evaluate_dataset(self, dataset):

        results = []

        for index, test_case in enumerate(
            dataset,
            start=1
        ):

            print("\n" + "=" * 70)
            print(
                f"Evaluating question {index}/{len(dataset)}"
            )
            print(f"Question: {test_case['question']}")
            print("=" * 70)

            result = self.evaluate_single_question(
                test_case
            )

            results.append(result)

            print("\nRetrieval metrics:")
            print(result["retrieval_metrics"])

            print("\nAnswer metrics:")
            print(result["answer_metrics"])

            print("\nCitation metrics:")
            print(result["citation_metrics"])

            print("\nLLM Judge metrics:")
            print(result["judge_metrics"])

        return results

    # --------------------------------------------------
    # 5. Calculate average metrics
    # --------------------------------------------------

    @staticmethod
    def calculate_average_metrics(results, metric_name):

        if not results:
            return {}

        metric_keys = results[0][metric_name].keys()

        averages = {}

        for key in metric_keys:

            valid_values = [
                result[metric_name][key]
                for result in results
                if isinstance(
                    result[metric_name].get(key),
                    (int, float)
                )
                and not isinstance(
                    result[metric_name].get(key),
                    bool
                )
            ]

            averages[key] = (
                round(
                    sum(valid_values) / len(valid_values),
                    4
                )
                if valid_values
                else None
            )

        return averages

    # --------------------------------------------------
    # 6. Build and save report
    # --------------------------------------------------

    def build_report(
        self,
        results,
        save_path="reports/rag_evaluation_report.json"
    ):

        if not results:
            raise ValueError(
                "Cannot build a report without evaluation results."
            )

        average_retrieval_metrics = (
            self.calculate_average_metrics(
                results,
                "retrieval_metrics"
            )
        )

        average_answer_metrics = (
            self.calculate_average_metrics(
                results,
                "answer_metrics"
            )
        )

        average_citation_metrics = (
            self.calculate_average_metrics(
                results,
                "citation_metrics"
            )
        )

        average_judge_metrics = (
            self.calculate_average_metrics(
                results,
                "judge_metrics"
            )
        )

        report = {
            "total_questions": len(results),
            "average_retrieval_metrics": average_retrieval_metrics,
            "average_answer_metrics": average_answer_metrics,
            "average_citation_metrics": average_citation_metrics,
            "average_judge_metrics": average_judge_metrics,
            "individual_results": results
        }

        output_path = Path(save_path)

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with output_path.open(
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                report,
                file,
                indent=4,
                ensure_ascii=False
            )

        print(
            f"\nEvaluation report saved to: {output_path}"
        )

        return report
