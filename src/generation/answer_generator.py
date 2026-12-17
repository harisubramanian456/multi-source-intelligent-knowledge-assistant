import hashlib
import time

from typer import prompt
from src.generation.llm import get_llm
from src.generation.prompt import ANSWER_PROMPT


class AnswerGenerator:

    def __init__(self):

        self.llm = get_llm()

    @staticmethod
    def get_document_key(document):

        metadata = document.metadata

        unique_content = (
            str(metadata.get("source", ""))
            + str(metadata.get("section", ""))
            + str(metadata.get("page", ""))
            + document.page_content
        )

        return hashlib.sha256(
            unique_content.encode("utf-8")
        ).hexdigest()

    def remove_duplicate_results(self, ranked_results):

        unique_results = []
        seen = set()

        for result in ranked_results:

            document = result["document"]

            key = self.get_document_key(document)

            if key in seen:
                continue

            seen.add(key)
            unique_results.append(result)

        return unique_results

    def prepare_context(self, ranked_results):

        ranked_results = self.remove_duplicate_results(
            ranked_results
        )

        context_parts = []
        sources = []

        for index, result in enumerate(
            ranked_results,
            start=1
        ):

            document = result["document"]
            metadata = document.metadata

            source_id = f"S{index}"

            source = {
                "source_id": source_id,
                "file_name": metadata.get(
                    "file_name",
                    "Unknown"
                ),
                "source": metadata.get(
                    "source",
                    "Unknown"
                ),
                "section": metadata.get(
                    "section",
                    "General"
                ),
                "page": metadata.get("page"),
                "rerank_score": result.get(
                    "rerank_score"
                ),
            }

            context_parts.append(
                f"""
[{source_id}]
Document: {source["file_name"]}
Section: {source["section"]}
Content:
{document.page_content}
"""
            )

            sources.append(source)

        context = "\n\n".join(context_parts)

        return context, sources

    def generate_answer(self, question, ranked_results):

        if not ranked_results:
            return {
                "answer": (
                    "I could not find relevant information "
                    "in the available documents."
                ),
                "sources": [],
            }

        context, sources = self.prepare_context(
            ranked_results
        )

        prompt = ANSWER_PROMPT.invoke(
            {
                "question": question,
                "context": context,
            }
        )

        time.sleep(5)
        response = self.llm.invoke(prompt)

        answer = response.content

        if isinstance(answer, list):

            answer = "\n".join(
                str(item.get("text", item))
                if isinstance(item, dict)
                else str(item)
                for item in answer
            )

        return {
            "answer": str(answer),
            "sources": sources,
        }