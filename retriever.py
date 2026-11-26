import os
import json
import faiss

from sentence_transformers import SentenceTransformer

from document_processor import read_document_sections
from text_chunker import split_document_sections


MODEL_NAME = "all-MiniLM-L6-v2"


def build_search_index():

    folder = "documents"
    database = "database"

    os.makedirs(database, exist_ok=True)

    model = SentenceTransformer(MODEL_NAME)

    all_chunks = []
    metadata = []

    # Process all teacher-uploaded documents
    for filename in os.listdir(folder):

        if filename.lower().endswith((".pdf", ".pptx")):

            path = os.path.join(folder, filename)

            print("Processing:", filename)

            sections = read_document_sections(path)

            chunks = split_document_sections(sections)

            for chunk in chunks:

                all_chunks.append(chunk["text"])

                metadata.append({
                    "source": filename,
                    "location": chunk["location"],
                    "text": chunk["text"]
                })

    if not all_chunks:
        print("No document content found.")
        return

    print("Creating embeddings...")

    embeddings = model.encode(
        all_chunks,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    embeddings = embeddings.astype("float32")

    index = faiss.IndexFlatIP(embeddings.shape[1])

    index.add(embeddings)

    # Save the search index
    faiss.write_index(
        index,
        os.path.join(database, "index.faiss")
    )

    # Save document metadata
    with open(
        os.path.join(database, "metadata.json"),
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            metadata,
            file,
            ensure_ascii=False,
            indent=4
        )

    print("\nSearch index created successfully!")
    print("Total chunks indexed:", len(all_chunks))


def search_documents(question, top_k=3):

    database = "database"

    index_path = os.path.join(database, "index.faiss")
    metadata_path = os.path.join(database, "metadata.json")

    if not os.path.exists(index_path) or not os.path.exists(metadata_path):
        print("Search index not found. Update the knowledge base first.")
        return []

    model = SentenceTransformer(MODEL_NAME)

    index = faiss.read_index(index_path)

    with open(
        metadata_path,
        "r",
        encoding="utf-8"
    ) as file:

        metadata = json.load(file)

    question_embedding = model.encode(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True
    ).astype("float32")

    actual_k = min(top_k, index.ntotal)

    scores, indices = index.search(
        question_embedding,
        actual_k
    )

    results = []

    for score, idx in zip(scores[0], indices[0]):

        if idx == -1:
            continue

        results.append({
            "score": float(score),
            "source": metadata[idx]["source"],
            "location": metadata[idx]["location"],
            "text": metadata[idx]["text"]
        })

    return results


if __name__ == "__main__":

    build_search_index()

    question = input("\nAsk a question about your lecture: ")

    results = search_documents(question)

    print("\nRelevant lecture sections:")

    for result in results:

        print("\nSource:", result["source"])
        print("Location:", result["location"])
        print("Similarity score:", round(result["score"], 3))
        print("Content:", result["text"])