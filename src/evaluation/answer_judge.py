
import json
import re
import time

from src.generation.llm import get_llm


class AnswerJudge:

    def __init__(self):
        self.llm = get_llm()

    @staticmethod
    def prepare_context(documents):
        return "\n\n".join(
            document.page_content
            for document in documents
        )

    @staticmethod
    def extract_json(response_text):

        response_text = str(response_text).strip()

        # Remove Markdown code fences.
        response_text = re.sub(
            r"^```(?:json)?\s*|\s*```$",
            "",
            response_text,
            flags=re.IGNORECASE
        ).strip()

        # First attempt: parse the complete response.
        try:
            return json.loads(
                response_text,
                strict=False
            )

        except json.JSONDecodeError:
            pass

        # Second attempt: extract a JSON object.
        match = re.search(
            r"\{.*\}",
            response_text,
            flags=re.DOTALL
        )

        if match:
            try:
                return json.loads(
                    match.group(),
                    strict=False
                )

            except json.JSONDecodeError:
                pass

        raise ValueError(
            "Could not parse judge response as JSON."
        )

    def evaluate(
        self,
        question,
        generated_answer,
        expected_answer,
        retrieved_documents
    ):

        context = self.prepare_context(
            retrieved_documents
        )

        prompt = f"""
You are an expert evaluator for a Retrieval-Augmented Generation system.

Evaluate the generated answer using the question, reference answer,
and retrieved document context.

QUESTION:
{question}

REFERENCE ANSWER:
{expected_answer}

RETRIEVED DOCUMENT CONTEXT:
{context}

GENERATED ANSWER:
{generated_answer}

Evaluate these three dimensions:

1. faithfulness:
Does the generated answer contain claims supported by the retrieved context?

2. answer_relevance:
Does the generated answer directly answer the question?

3. correctness:
Is the generated answer factually consistent with the reference answer
and retrieved context? Do not penalize additional correct information.

SCORING:
Give each dimension an integer score from 1 to 5.

1 = Very poor
2 = Poor
3 = Partially satisfactory
4 = Good
5 = Excellent

Do not reward unsupported claims.
If context is insufficient, lower the faithfulness score.
Do not assume information that is not present in the context.

Return ONLY valid JSON in this exact structure:

{{
    "faithfulness_score": 1,
    "faithfulness_reason": "Explanation",
    "answer_relevance_score": 1,
    "answer_relevance_reason": "Explanation",
    "correctness_score": 1,
    "correctness_reason": "Explanation"
}}
"""

        try:

            # Reduce Gemini API rate-limit errors.
            time.sleep(5)

            response = self.llm.invoke(prompt)

            content = response.content

            if isinstance(content, list):
                content = "\n".join(
                    str(item.get("text", item))
                    if isinstance(item, dict)
                    else str(item)
                    for item in content
                )

            result = self.extract_json(content)

            score_fields = [
                "faithfulness_score",
                "answer_relevance_score",
                "correctness_score",
            ]

            for field in score_fields:

                score = result.get(field)

                if (
                    not isinstance(score, (int, float))
                    or isinstance(score, bool)
                    or not 1 <= score <= 5
                ):
                    raise ValueError(
                        f"Invalid judge score: {field}"
                    )

                result[field] = float(score)

            return result

        except Exception as error:

            print(
                "Answer judge evaluation failed:",
                str(error)
            )

            return {
                "faithfulness_score": None,
                "faithfulness_reason": "Judge evaluation failed.",
                "answer_relevance_score": None,
                "answer_relevance_reason": "Judge evaluation failed.",
                "correctness_score": None,
                "correctness_reason": "Judge evaluation failed.",
            }
