
import hashlib


class HybridRetriever:

    def __init__(
        self,
        dense_retriever,
        bm25_retriever,
        rrf_k=60,
        top_k=10,
    ):

        self.dense_retriever = dense_retriever
        self.bm25_retriever = bm25_retriever

        self.rrf_k = rrf_k
        self.top_k = top_k

    @staticmethod
    def document_key(document):

        unique_text = (
            document.metadata.get("source", "")
            + document.page_content
        )

        return hashlib.sha256(
            unique_text.encode("utf-8")
        ).hexdigest()

    def reciprocal_rank_fusion(self, ranked_lists):

        scores = {}
        documents = {}

        for ranked_list in ranked_lists:

            for rank, document in enumerate(
                ranked_list,
                start=1
            ):

                key = self.document_key(document)

                # Reciprocal Rank Fusion formula
                score = 1 / (self.rrf_k + rank)

                scores[key] = scores.get(key, 0) + score

                documents[key] = document

        ranked_documents = sorted(
            documents.keys(),
            key=lambda key: scores[key],
            reverse=True
        )

        return [
            documents[key]
            for key in ranked_documents[:self.top_k]
        ]

    def retrieve(self, query: str):

        dense_results = self.dense_retriever.retrieve(
            query
        )

        bm25_results = self.bm25_retriever.retrieve(
            query
        )

        fused_results = self.reciprocal_rank_fusion(
            [
                dense_results,
                bm25_results
            ]
        )

        return fused_results
