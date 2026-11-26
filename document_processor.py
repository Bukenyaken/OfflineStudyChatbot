import pymupdf
import os
from pptx import Presentation


def read_pdf_sections(file_path):
    """Extract PDF text while preserving page numbers."""

    document = pymupdf.open(file_path)
    sections = []

    for page_number, page in enumerate(document, start=1):

        text = page.get_text().strip()

        if text:
            sections.append({
                "location": f"Page {page_number}",
                "text": text
            })

    document.close()
    return sections


def read_powerpoint_sections(file_path):
    """Extract PowerPoint text while preserving slide numbers."""

    presentation = Presentation(file_path)
    sections = []

    for slide_number, slide in enumerate(presentation.slides, start=1):

        slide_text = []

        for shape in slide.shapes:

            if shape.has_text_frame:
                if shape.text.strip():
                    slide_text.append(shape.text.strip())

        text = "\n".join(slide_text)

        if text.strip():
            sections.append({
                "location": f"Slide {slide_number}",
                "text": text
            })

    return sections


def read_document_sections(file_path):
    """Read a document and preserve its page or slide information."""

    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":
        return read_pdf_sections(file_path)

    elif extension == ".pptx":
        return read_powerpoint_sections(file_path)

    else:
        return []


def read_document(file_path):
    """Return all document text as one string."""

    sections = read_document_sections(file_path)

    return "\n\n".join(
        f"[{section['location']}]\n{section['text']}"
        for section in sections
    )


if __name__ == "__main__":

    folder = "documents"

    for filename in os.listdir(folder):

        if filename.lower().endswith((".pdf", ".pptx")):

            path = os.path.join(folder, filename)

            print("\nReading:", filename)

            sections = read_document_sections(path)

            print("Total pages/slides:", len(sections))

            for section in sections[:3]:
                print("\nLocation:", section["location"])
                print("Content:", section["text"][:500])