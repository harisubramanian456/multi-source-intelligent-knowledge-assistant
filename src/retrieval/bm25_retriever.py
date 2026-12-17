
from langchain_community.retrievers import BM25Retriever


class BM25DocumentRetriever:

    def __init__(self, documents, top_k=10):

        if not documents:
            raise ValueError(
                "Cannot create BM25 retriever without documents."
            )

        self.retriever = BM25Retriever.from_documents(
            documents,
            k=top_k
        )

    def retrieve(self, query: str):

        return self.retriever.invoke(query)
