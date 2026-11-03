import pymupdf
import os

def read_pdf(file_path):
    document = pymupdf.open(file_path)

    text = ""

    for page_number, page in enumerate(document):
        text += f"\n[Page {page_number + 1}]\n"
        text += page.get_text()

    document.close()
    return text


if __name__ == "__main__":
    folder = "documents"

    for filename in os.listdir(folder):
        if filename.lower().endswith(".pdf"):
            path = os.path.join(folder, filename)

            print("\nReading:", filename)

            content = read_pdf(path)

            print(content[:2000])