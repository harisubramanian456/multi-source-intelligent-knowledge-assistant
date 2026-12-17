
class DenseRetriever:

    def __init__(self, vector_store, top_k=10):

        self.retriever = vector_store.vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={
                "k": top_k
            }
        )

    def retrieve(self, query: str):

        return self.retriever.invoke(query)
