
import re

from collections import defaultdict

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_by_structure(documents):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=100,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            "",
        ],
    )

    structured_chunks = []

    for document in documents:

        lines = document.page_content.splitlines()

        heading_stack = []
        section_text = []

        def save_section():

            if not section_text:
                return

            content = "\n".join(section_text).strip()

            if not content:
                return

            section_path = " > ".join(heading_stack)

            section_document = Document(
                page_content=content,
                metadata={
                    **document.metadata,
                    "section": section_path,
                }
            )

            chunks = splitter.split_documents(
                [section_document]
            )

            structured_chunks.extend(chunks)

        for line in lines:

            match = re.match(
                r"^(#{1,6})\s+(.+)$",
                line.strip()
            )

            if match:

                save_section()
                section_text = []

                level = len(match.group(1))
                heading = match.group(2).strip()

                heading_stack = heading_stack[:level - 1]
                heading_stack.append(heading)

            else:
                section_text.append(line)

        save_section()

    return structured_chunks


def chunk_pdf_blocks(blocks):

    detected_blocks = []

    # Detect headings using PDF typography
    for block in blocks:

        if block.metadata.get("block_type"):
            detected_blocks.append(block)
        else:
            detected_blocks.append(block)

    # Group paragraphs under their section headings
    sections = defaultdict(list)
    section_metadata = {}

    for block in detected_blocks:

        metadata = block.metadata

        block_type = metadata.get("block_type", "paragraph")

        if block_type == "heading":
            continue

        if block_type == "document_title":
            continue

        section = metadata.get("section", "General")

        sections[section].append(block.page_content)

        section_metadata[section] = metadata

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=100,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            "",
        ],
    )

    chunks = []

    for section, paragraphs in sections.items():

        content = "\n\n".join(paragraphs).strip()

        if not content:
            continue

        metadata = section_metadata[section]

        section_document = Document(
            page_content=content,
            metadata={
                **metadata,
                "section": section,
                "chunking_method": "pdf_structure",
            }
        )

        section_chunks = splitter.split_documents(
            [section_document]
        )

        chunks.extend(section_chunks)

    return chunks
