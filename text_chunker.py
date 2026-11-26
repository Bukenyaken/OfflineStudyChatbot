def split_text(text, chunk_size=500, overlap=100):
    """Split text into overlapping chunks."""

    words = text.split()
    chunks = []

    start = 0

    while start < len(words):

        end = start + chunk_size
        chunk = " ".join(words[start:end])

        if chunk.strip():
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def split_document_sections(sections, chunk_size=500, overlap=100):
    """
    Split document sections while preserving
    their page or slide locations.
    """

    all_chunks = []

    for section in sections:

        words = section["text"].split()
        start = 0

        while start < len(words):

            end = start + chunk_size
            chunk = " ".join(words[start:end])

            if chunk.strip():

                all_chunks.append({
                    "location": section["location"],
                    "text": chunk
                })

            start += chunk_size - overlap

    return all_chunks


if __name__ == "__main__":

    import os
    from document_processor import read_document_sections

    folder = "documents"

    for filename in os.listdir(folder):

        if filename.lower().endswith((".pdf", ".pptx")):

            path = os.path.join(folder, filename)

            sections = read_document_sections(path)

            chunks = split_document_sections(sections)

            print("\nDocument:", filename)
            print("Total chunks:", len(chunks))

            if chunks:
                print("\nFirst chunk location:")
                print(chunks[0]["location"])

                print("\nFirst chunk content:")
                print(chunks[0]["text"])