import pymupdf
import os
from pptx import Presentation


def read_pdf(file_path):
    document = pymupdf.open(file_path)
    text = ""

    for page_number, page in enumerate(document):
        text += f"\n[Page {page_number + 1}]\n"
        text += page.get_text()

    document.close()
    return text


def read_powerpoint(file_path):
    presentation = Presentation(file_path)
    text = ""

    for slide_number, slide in enumerate(presentation.slides):
        text += f"\n[Slide {slide_number + 1}]\n"

        for shape in slide.shapes:
            if shape.has_text_frame:
                text += shape.text + "\n"

    return text


def read_document(file_path):
    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":
        return read_pdf(file_path)

    elif extension == ".pptx":
        return read_powerpoint(file_path)

    else:
        return ""


if __name__ == "__main__":
    folder = "documents"

    for filename in os.listdir(folder):
        path = os.path.join(folder, filename)

        if filename.lower().endswith((".pdf", ".pptx")):
            print("\nReading:", filename)

            content = read_document(path)

            print("Extracted characters:", len(content))
            print("\nFirst 2000 characters:")
            print(content[:2000])