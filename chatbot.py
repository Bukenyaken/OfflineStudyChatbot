import ollama
from retriever import search_documents
from evidence_checker import check_evidence

MODEL_NAME = "llama3.2:3b"


def generate_answer(question):

    # Step 1: Retrieve relevant passages
    results = search_documents(question, top_k=3)

    if not results:
        return {
            "answer": "I could not find relevant information in your study materials.",
            "supported": False,
            "score": 0,
            "sources": []
        }

    context = ""

    for i, result in enumerate(results, start=1):
        context += (
            f"\nSource {i}: {result['source']}\n"
            f"{result['text']}\n"
        )

    # Step 2: Generate an answer using Llama
    prompt = f"""
You are an offline study assistant.

Answer using ONLY the supplied study materials.
Do not add facts from your general knowledge.

If the materials do not contain enough information,
say that there is insufficient information.

STUDY MATERIALS:
{context}

STUDENT QUESTION:
{question}

Give a clear and simple answer.
"""

    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    answer = response["message"]["content"]

    # Step 3: Check whether the answer overlaps with evidence
    passages = [result["text"] for result in results]

    evidence = check_evidence(answer, passages)

    # Step 4: Control the response
    if evidence["supported"]:
        final_answer = answer
    else:
        final_answer = (
            "Insufficient supporting evidence. "
            "I cannot confidently provide this answer "
            "from the available study materials."
        )

    return {
        "answer": final_answer,
        "supported": evidence["supported"],
        "score": evidence["score"],
        "message": evidence["message"],
        "sources": list(set(result["source"] for result in results))
    }


if __name__ == "__main__":

    question = input("Ask your study question: ")

    result = generate_answer(question)

    print("\nCHATBOT ANSWER:")
    print(result["answer"])

    print("\nEVIDENCE CHECK:")
    print("Supported:", result["supported"])
    print("Evidence score:", result["score"])
    print("Explanation:", result["message"])

    print("\nSOURCES:")
    for source in result["sources"]:
        print("-", source)