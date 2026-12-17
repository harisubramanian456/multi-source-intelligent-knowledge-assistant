
from sentence_transformers import CrossEncoder


class DocumentReranker:

    def __init__(
        self,
        model_name="cross-encoder/ms-marco-MiniLM-L-6-v2",
        top_k=4,
    ):

        self.model = CrossEncoder(model_name)

        self.top_k = top_k

    def rerank(self, query, documents):

        if not documents:
            return []

        pairs = [
            [
                query,
                document.page_content
            ]
            for document in documents
        ]

        scores = self.model.predict(pairs)

        ranked_results = sorted(
            zip(documents, scores),
            key=lambda item: float(item[1]),
            reverse=True
        )

        return [
            {
                "document": document,
                "rerank_score": float(score)
            }
            for document, score in ranked_results[:self.top_k]
        ]
