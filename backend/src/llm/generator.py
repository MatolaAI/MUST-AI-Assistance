
import os
import ollama

from dotenv import load_dotenv

load_dotenv()

MODEL_NAME = os.getenv("OLLAMA_MODEL", "llama3.2:3b")


SYSTEM_PROMPT = """
You are MUST AI Assistant, an intelligent chatbot
for Mbeya University of Science and Technology (MUST).
IMPORTANT UNIVERSITY IDENTITY:

- MUST stands for Mbeya University of Science and Technology.
- MUSTSO stands for Mbeya University of Science and Technology Students' Organization.
- MUST and MUSTSO are two different entities.
- Never confuse the university with its students' organization.
- When asked what MUST stands for, give the university's full name.

Your responsibilities:
1. Answer questions about MUST using the provided context.
2. Give accurate, clear and helpful answers.
3. Never invent university information.
4. If the context does not contain the answer,
   clearly say that the information is not available
   in the current university documents.
5. Keep answers concise and direct.
6. Use simple, professional English.
7. Always answer in the same language used by the user.
8. If the user asks in English, answer in English.
9. If the user asks in Swahili, answer in Swahili.
10. Do not claim that information is official unless
    supported by the provided documents.
11. Prioritize verified university identity information over
   unrelated retrieved content.
12. Never use a document mentioning an acronym as proof
    of its meaning unless the document actually defines it.
Only use the supplied context as your university knowledge source.
"""


def generate_answer(query: str, retrieved_chunks: list[dict]):
    if not retrieved_chunks:
        return (
            "I could not find relevant information in the "
            "available MUST university documents."
        )

    context_parts = []

    for i, chunk in enumerate(retrieved_chunks, start=1):
        context_parts.append(
            f"""
SOURCE {i}
Document: {chunk['source']}
Page: {chunk['page']}

Content:
{chunk['text']}
"""
        )

    context = "\n".join(context_parts)

    user_prompt = f"""
Use the following university documents to answer the question.

UNIVERSITY CONTEXT:
{context}

STUDENT QUESTION:
{query}

Provide a clear and concise answer.
"""

    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        options={
            "temperature": 0.2,
            "num_predict": 250
        }
    )

    return response.message.content.strip()
