def split_text(text, chunk_size=500, overlap=100):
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


if __name__ == "__main__":
    from document_processor import read_document
    import os

    folder = "documents"

    for filename in os.listdir(folder):
        if filename.lower().endswith((".pdf", ".pptx")):
            path = os.path.join(folder, filename)

            text = read_document(path)
            chunks = split_text(text)

            print("\nDocument:", filename)
            print("Total chunks:", len(chunks))

            if chunks:
                print("\nFirst chunk:")
                print(chunks[0])