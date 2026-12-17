
from langchain_core.documents import Document


def detect_headings(blocks):

    font_sizes = [
        round(doc.metadata["max_font_size"])
        for doc in blocks
        if doc.metadata.get("max_font_size") is not None
    ]

    if not font_sizes:
        return []

    # Baseline for the current sample PDF
    body_size = min(font_sizes)

    print("Detected body font size:", body_size)

    document_title = None
    heading_stack = []

    structured_blocks = []

    for doc in blocks:

        text = doc.page_content.strip()

        if not text:
            continue

        font_size = round(doc.metadata["max_font_size"])
        is_bold = doc.metadata.get("is_bold", False)

        if font_size >= body_size + 10:

            block_type = "document_title"
            heading_level = 0

            document_title = text
            heading_stack = []

        elif font_size >= body_size + 6:

            block_type = "heading"
            heading_level = 1

            heading_stack = [text]

        elif font_size >= body_size + 2:

            block_type = "heading"
            heading_level = 2

            heading_stack = heading_stack[:1]
            heading_stack.append(text)

        elif is_bold and font_size > body_size:

            block_type = "heading"
            heading_level = 2

            heading_stack = heading_stack[:1]
            heading_stack.append(text)

        else:

            block_type = "paragraph"
            heading_level = None

        section_path = " > ".join(heading_stack)

        enriched_document = Document(
            page_content=text,
            metadata={
                **doc.metadata,
                "document_title": document_title,
                "block_type": block_type,
                "heading_level": heading_level,
                "section": section_path,
            }
        )

        structured_blocks.append(enriched_document)

    return structured_blocks
