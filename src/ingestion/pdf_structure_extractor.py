
import pymupdf

from langchain_core.documents import Document


def extract_pdf_structure(file_path: str):

    pdf = pymupdf.open(file_path)

    structured_documents = []

    try:
        for page_number, page in enumerate(pdf, start=1):

            page_data = page.get_text("dict")

            for block_index, block in enumerate(page_data["blocks"]):

                if block["type"] != 0:
                    continue

                lines = block.get("lines", [])

                block_text = "\n".join(
                    "".join(
                        span["text"]
                        for span in line["spans"]
                    )
                    for line in lines
                ).strip()

                if not block_text:
                    continue

                spans = [
                    span
                    for line in lines
                    for span in line["spans"]
                ]

                if not spans:
                    continue

                font_sizes = [
                    span["size"]
                    for span in spans
                ]

                fonts = list({
                    span["font"]
                    for span in spans
                })

                is_bold = any(
                    "bold" in span["font"].lower()
                    for span in spans
                )

                document = Document(
                    page_content=block_text,
                    metadata={
                        "source": file_path,
                        "page": page_number,
                        "block_index": block_index,
                        "bbox": list(block["bbox"]),
                        "max_font_size": max(font_sizes),
                        "min_font_size": min(font_sizes),
                        "fonts": fonts,
                        "is_bold": is_bold,
                        "file_type": "pdf",
                    }
                )

                structured_documents.append(document)

    finally:
        pdf.close()

    return structured_documents
