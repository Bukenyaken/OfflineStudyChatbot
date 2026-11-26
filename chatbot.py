import ollama

from retriever import search_documents
from evidence_checker import check_evidence


MODEL_NAME = "llama3.2:3b"


def generate_answer(question):

    # STEP 1: Retrieve relevant study materials
    results = search_documents(question, top_k=3)

    if not results:
        return {
            "answer": "I could not find relevant information in your study materials.",
            "supported": False,
            "score": 0.0,
            "message": "No relevant documents were retrieved.",
            "sentence_results": [],
            "sources": []
        }

    # STEP 2: Prepare retrieved context
    context = ""

    for i, result in enumerate(results, start=1):

        context += (
            f"\nSource {i}: {result['source']} "
            f"({result['location']})\n"
            f"{result['text']}\n"
        )

    # STEP 3: Generate an answer using local Llama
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

    # STEP 4: Check the answer against retrieved evidence
    passages = [
        result["text"] for result in results
    ]

    evidence = check_evidence(answer, passages)

    # STEP 5: Control the final response
    if evidence["supported"]:
        final_answer = answer
    else:
        final_answer = (
            "Insufficient supporting evidence. "
            "I cannot confidently provide this answer "
            "from the available study materials."
        )

    # STEP 6: Collect unique document references
    source_refs = []
    seen = set()

    for result in results:

        reference = (
            result["source"],
            result["location"]
        )

        if reference not in seen:

            seen.add(reference)

            source_refs.append({
                "source": result["source"],
                "location": result["location"]
            })

    # STEP 7: Return results
    return {
        "answer": final_answer,
        "supported": evidence["supported"],
        "score": evidence["score"],
        "message": evidence["message"],
        "sentence_results": evidence["sentence_results"],
        "sources": source_refs
    }


# RUN CHATBOT FROM COMMAND PROMPT
if __name__ == "__main__":

    question = input("Ask your study question: ")

    result = generate_answer(question)

    print("\nCHATBOT ANSWER:")
    print(result["answer"])

    print("\nEVIDENCE CHECK:")
    print("Supported:", result["supported"])
    print("Evidence score:", result["score"])
    print("Explanation:", result["message"])

    print("\nSENTENCE-LEVEL EVIDENCE:")

    for item in result["sentence_results"]:

        print("\nSentence:", item["sentence"])
        print("Score:", item["score"])
        print("Supported:", item["supported"])

    print("\nSOURCES:")

    for source in result["sources"]:

        print(
            "-", source["source"],
            "|", source["location"]
        )