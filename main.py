
# from src.ingestion.document_loader import load_document

# file_path = "data/documents/company_policy.txt"

# documents = load_document(file_path)

# print("Total documents:", len(documents))

# for doc in documents:
#     print("\nExtracted Content:")
#     print(doc.page_content)

#     print("\nMetadata:")
#     print(doc.metadata)


# from src.ingestion.text_cleaner import clean_text

# sample_text = """
# Employees   are eligible for 

# 12 days of causal leave per year.  Please submit your leave requests in advance."""

# cleaned_text = clean_text(sample_text)

# print("before cleaning:")
# print(sample_text)
# print("\nAfter cleaning:")
# print(cleaned_text)


# from src.ingestion.document_loader import load_document
# from src.ingestion.text_cleaner import clean_text
# from src.chunking.structure_aware_chunker import split_by_structure

# # Step 1: Load document
# documents = load_document("data/documents/company_policy.txt")

# # Step 2: Clean document
# for doc in documents:
#     doc.page_content = clean_text(doc.page_content)

# # Step 3: Structure-aware chunking
# chunks = split_by_structure(documents)

# # Step 4: Display chunks
# print("Total chunks:", len(chunks))

# for index, chunk in enumerate(chunks):

#     print(f"\n--- CHUNK {index + 1} ---")
#     print("Content:", chunk.page_content)
#     print("Metadata:", chunk.metadata)

# from src.ingestion.document_loader import load_document

# documents = load_document("data/documents/company_policy.txt")

# print("Number of documents:", len(documents))

# for doc in documents:
#     print("\n--- ORIGINAL DOCUMENT ---")
#     print(repr(doc.page_content))


# from src.ingestion.document_loader import load_document
# from src.chunking.structure_aware_chunker import split_by_structure

# # Step 1: Load document
# documents = load_document("data/documents/company_policy.txt")

# # Step 2: Structure-aware chunking
# # Do not flatten newlines before detecting headings!
# chunks = split_by_structure(documents)

# # Step 3: Display chunks
# print("Total chunks:", len(chunks))

# for index, chunk in enumerate(chunks):

#     print(f"\n--- CHUNK {index + 1} ---")
#     print("Content:", chunk.page_content)
#     print("Metadata:", chunk.metadata)



# from src.ingestion.pdf_structure_extractor import extract_pdf_structure

# pdf_path = "data/documents/employee_handbook.pdf"

# documents = extract_pdf_structure(pdf_path)

# print("Total text blocks:", len(documents))

# for index, doc in enumerate(documents):

#     print(f"\n--- BLOCK {index + 1} ---")

#     print("Text:", doc.page_content)

#     print("Page:", doc.metadata["page"])

#     print("Font size:", doc.metadata["max_font_size"])

#     print("Bold:", doc.metadata["is_bold"])

#     print("Position:", doc.metadata["bbox"])




# from src.ingestion.pdf_structure_extractor import extract_pdf_structure
# from src.chunking.pdf_heading_detector import detect_headings

# pdf_path = "data/documents/employee_handbook.pdf"

# # Step 1: Extract PDF blocks
# blocks = extract_pdf_structure(pdf_path)

# # Step 2: Detect headings
# structured_blocks = detect_headings(blocks)

# # Step 3: Display results
# for index, doc in enumerate(structured_blocks):

#     print(f"\n--- BLOCK {index + 1} ---")

#     print("Text:", doc.page_content)

#     print("Type:", doc.metadata["block_type"])

#     print("Heading Level:", doc.metadata["heading_level"])

#     print("Section:", doc.metadata["section"])

#     print("Document Title:", doc.metadata["document_title"])






# from src.ingestion.pipeline import process_directory


# def main():

#     print("======================================")
#     print("MULTI-SOURCE KNOWLEDGE ASSISTANT")
#     print("DOCUMENT INGESTION PIPELINE")
#     print("======================================")

#     chunks = process_directory()

#     if not chunks:
#         print("\nNo chunks generated.")
#         return

#     print("\n========== SAMPLE OUTPUT ==========")

#     for index, chunk in enumerate(chunks[:5], start=1):

#         print(f"\n--- CHUNK {index} ---")

#         print("\nContent:")
#         print(chunk.page_content)

#         print("\nMetadata:")
#         print(chunk.metadata)

#     print("\nIngestion pipeline completed successfully.")


# if __name__ == "__main__":
#     main()



# from src.ingestion.pipeline import process_directory
# from src.vectorstore.chroma_store import ChromaVectorStore


# def main():

#     print("\n======================================")
#     print("MULTI-SOURCE KNOWLEDGE ASSISTANT")
#     print("EMBEDDINGS + VECTOR DATABASE")
#     print("======================================")

#     # Step 1: Process documents
#     chunks = process_directory()

#     if not chunks:
#         print("No chunks generated.")
#         return

#     # Step 2: Initialize ChromaDB
#     vector_store = ChromaVectorStore()

#     # Step 3: Store document chunks
#     vector_store.add_documents(chunks)

#     # Step 4: Check database count
#     count = vector_store.get_collection_count()

#     print("\n========== DATABASE SUMMARY ==========")
#     print("Total stored chunks:", count)
#     print("======================================")

#     # Step 5: Test similarity search
#     query = "How many casual leave days are employees eligible for?"

#     print("\n========== RETRIEVAL TEST ==========")
#     print("Question:", query)

#     results = vector_store.similarity_search(
#         query=query,
#         k=4
#     )

#     for index, document in enumerate(results, start=1):

#         print(f"\n--- RESULT {index} ---")

#         print("Content:")
#         print(document.page_content)

#         print("\nSource:")
#         print(document.metadata.get("source"))

#         print("\nSection:")
#         print(document.metadata.get("section"))

#     print("\nVector database pipeline completed successfully.")


# if __name__ == "__main__":
#     main()




# from src.ingestion.pipeline import process_directory

# from src.vectorstore.chroma_store import ChromaVectorStore

# from src.retrieval.dense_retriever import DenseRetriever
# from src.retrieval.bm25_retriever import BM25DocumentRetriever
# from src.retrieval.hybrid_retriever import HybridRetriever
# from src.retrieval.reranker import DocumentReranker


# def main():

#     print("\n======================================")
#     print("MULTI-SOURCE KNOWLEDGE ASSISTANT")
#     print("HYBRID RETRIEVAL + RERANKING")
#     print("======================================")

#     # Step 1: Ingest documents
#     chunks = process_directory()

#     if not chunks:
#         print("No chunks generated.")
#         return

#     # Step 2: Initialize ChromaDB
#     vector_store = ChromaVectorStore()

#     # Step 3: Store chunks
#     vector_store.add_documents(chunks)

#     # Step 4: Load all stored documents
#     stored_documents = vector_store.get_all_documents()

#     print("\nTotal documents in database:", len(stored_documents))

#     # Step 5: Initialize dense retriever
#     dense_retriever = DenseRetriever(
#         vector_store=vector_store,
#         top_k=10
#     )

#     # Step 6: Initialize BM25 retriever
#     bm25_retriever = BM25DocumentRetriever(
#         documents=stored_documents,
#         top_k=10
#     )

#     # Step 7: Initialize hybrid retriever
#     hybrid_retriever = HybridRetriever(
#         dense_retriever=dense_retriever,
#         bm25_retriever=bm25_retriever,
#         rrf_k=60,
#         top_k=10
#     )

#     # Step 8: Initialize reranker
#     reranker = DocumentReranker(
#         top_k=4
#     )

#     # Step 9: Ask a question
#     query = "How many casual leave days are employees eligible for?"

#     print("\n========== USER QUERY ==========")
#     print(query)

#     # Step 10: Hybrid retrieval
#     hybrid_results = hybrid_retriever.retrieve(query)

#     print("\nHybrid retrieved documents:", len(hybrid_results))

#     # Step 11: Reranking
#     final_results = reranker.rerank(
#         query=query,
#         documents=hybrid_results
#     )

#     # Step 12: Display final results
#     print("\n========== FINAL RERANKED RESULTS ==========")

#     for index, result in enumerate(final_results, start=1):

#         document = result["document"]

#         print(f"\n--- RESULT {index} ---")

#         print("Rerank score:", result["rerank_score"])

#         print("\nContent:")
#         print(document.page_content)

#         print("\nSource:")
#         print(document.metadata.get("source"))

#         print("\nSection:")
#         print(document.metadata.get("section"))

#     print("\nHybrid retrieval pipeline completed successfully.")


# if __name__ == "__main__":
#     main()



from src.ingestion.pipeline import process_directory

from src.vectorstore.chroma_store import ChromaVectorStore

from src.retrieval.dense_retriever import DenseRetriever
from src.retrieval.bm25_retriever import BM25DocumentRetriever
from src.retrieval.hybrid_retriever import HybridRetriever
from src.retrieval.reranker import DocumentReranker

from src.generation.answer_generator import AnswerGenerator


def main():

    print("\n======================================")
    print("MULTI-SOURCE KNOWLEDGE ASSISTANT")
    print("RAG ANSWER GENERATION")
    print("======================================")

    # Step 1: Ingest documents
    chunks = process_directory()

    if not chunks:
        print("No chunks generated.")
        return

    # Step 2: Initialize vector store
    vector_store = ChromaVectorStore()

    # Step 3: Store chunks
    vector_store.add_documents(chunks)

    # Step 4: Load stored documents
    stored_documents = vector_store.get_all_documents()

    print("\nTotal stored documents:", len(stored_documents))

    # Step 5: Initialize dense retriever
    dense_retriever = DenseRetriever(
        vector_store=vector_store,
        top_k=10
    )

    # Step 6: Initialize BM25 retriever
    bm25_retriever = BM25DocumentRetriever(
        documents=stored_documents,
        top_k=10
    )

    # Step 7: Initialize hybrid retriever
    hybrid_retriever = HybridRetriever(
        dense_retriever=dense_retriever,
        bm25_retriever=bm25_retriever,
        rrf_k=60,
        top_k=10
    )

    # Step 8: Initialize reranker
    reranker = DocumentReranker(
        top_k=4
    )

    # Step 9: Initialize answer generator
    answer_generator = AnswerGenerator()

    # Step 10: Ask a question
    query = "How many casual leave days are employees eligible for?"

    print("\n========== USER QUESTION ==========")
    print(query)

    # Step 11: Hybrid retrieval
    hybrid_results = hybrid_retriever.retrieve(query)

    print(
        "\nHybrid retrieved documents:",
        len(hybrid_results)
    )

    # Step 12: Reranking
    reranked_results = reranker.rerank(
        query=query,
        documents=hybrid_results
    )

    # Step 13: Generate grounded answer
    result = answer_generator.generate_answer(
        question=query,
        ranked_results=reranked_results
    )

    # Step 14: Display answer
    print("\n========== GENERATED ANSWER ==========")
    print(result["answer"])

    # Step 15: Display source references
    print("\n========== SOURCE REFERENCES ==========")

    for source in result["sources"]:

        print(f"\n[{source['source_id']}]")
        print("File:", source["file_name"])
        print("Section:", source["section"])

        if source["page"] is not None:
            print("Page:", source["page"])

        print("Location:", source["source"])

    print("\nRAG answer generation completed successfully.")


if __name__ == "__main__":
    main()
