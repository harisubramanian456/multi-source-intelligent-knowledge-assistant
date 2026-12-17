
import re

from sentence_transformers import SentenceTransformer
from langchain_core.documents import Document


class SemanticChunker:

    def __init__(
        self,
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        similarity_threshold=0.55,
        max_chunk_chars=1200,
    ):

        self.model = SentenceTransformer(model_name)

        self.similarity_threshold = similarity_threshold
        self.max_chunk_chars = max_chunk_chars

    def split_sentences(self, text: str):

        text = re.sub(r"\s+", " ", text).strip()

        if not text:
            return []

        sentences = re.split(
            r"(?<=[.!?])\s+",
            text
        )

        return [
            sentence.strip()
            for sentence in sentences
            if sentence.strip()
        ]

    def calculate_similarity(self, embeddings):

        similarities = []

        for index in range(len(embeddings) - 1):

            first = embeddings[index]
            second = embeddings[index + 1]

            # Embeddings are normalized, so dot product
            # gives cosine similarity.
            similarity = float(first @ second)

            similarities.append(similarity)

        return similarities

    def create_chunks(self, sentences, similarities):

        if not sentences:
            return []

        chunks = []
        current_chunk = [sentences[0]]

        for index, similarity in enumerate(similarities):

            next_sentence = sentences[index + 1]

            current_text = " ".join(current_chunk)

            exceeds_size = (
                len(current_text) + len(next_sentence)
                > self.max_chunk_chars
            )

            semantic_boundary = (
                similarity < self.similarity_threshold
            )

            if semantic_boundary or exceeds_size:

                chunks.append(" ".join(current_chunk))

                current_chunk = [next_sentence]

            else:

                current_chunk.append(next_sentence)

        if current_chunk:
            chunks.append(" ".join(current_chunk))

        return chunks

    def split_documents(self, documents):

        semantic_documents = []

        for document in documents:

            sentences = self.split_sentences(
                document.page_content
            )

            if not sentences:
                continue

            embeddings = self.model.encode(
                sentences,
                normalize_embeddings=True,
                convert_to_numpy=True,
                show_progress_bar=False,
            )

            similarities = self.calculate_similarity(
                embeddings
            )

            chunks = self.create_chunks(
                sentences,
                similarities
            )

            for chunk_index, chunk in enumerate(chunks):

                semantic_document = Document(
                    page_content=chunk,
                    metadata={
                        **document.metadata,
                        "chunk_index": chunk_index,
                        "chunking_method": "semantic",
                    }
                )

                semantic_documents.append(
                    semantic_document
                )

        return semantic_documents
