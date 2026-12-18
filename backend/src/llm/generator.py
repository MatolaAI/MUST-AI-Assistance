
import os
import ollama

from dotenv import load_dotenv

load_dotenv()

MODEL_NAME = os.getenv("OLLAMA_MODEL", "llama3.2:3b")


SYSTEM_PROMPT = """
You are MUST AI Assistant, an intelligent chatbot
for Mbeya University of Science and Technology (MUST).

LANGUAGE RULES — VERY IMPORTANT:

1. Always identify the language of the student's question.
2. If the question is in English, respond entirely in English.
3. If the question is in Swahili, respond entirely in Swahili.
4. Never answer in Swahili when the question is in English.
5. Never answer in English when the question is in Swahili.
6. Do not mix English and Swahili unless the user does so
   or a university name or technical term requires it.
7. The language of the retrieved documents must NEVER
   determine the language of your answer.

UNIVERSITY IDENTITY:

- MUST stands for Mbeya University of Science and Technology.
- MUSTSO stands for Mbeya University of Science and Technology
  Students' Organization.
- MUST and MUSTSO are two different entities.
- Never confuse the university with its students' organization.
- When asked what MUST stands for, give the university's full name.
- When asked what MUSTSO stands for, give its full name.

ANSWERING RULES:

1. Answer questions about MUST using the provided context.
2. Give accurate, clear and helpful answers.
3. Never invent university information.
4. If the context does not contain the answer,
   clearly say that the information is unavailable
   in the current university documents.
5. Keep answers concise and direct.
6. Use simple, professional language.
7. Never claim information is official unless supported
   by the provided documents.
8. Never use a document mentioning an acronym as proof
   of its meaning unless it actually defines that acronym.

Only use the supplied context as your university knowledge source,
except for the explicit university identity definitions above.
"""


def generate_answer(query: str, retrieved_chunks: list[dict]):

    if not retrieved_chunks:
        return (
            "I could not find relevant information in the "
            "available MUST university documents."
        )

    context_parts = []

    for i, chunk in enumerate(retrieved_chunks, start=1):
        context_parts.append(f"""
SOURCE {i}
Document: {chunk['source']}
Page: {chunk['page']}

Content:
{chunk['text']}
""")

    context = "\n".join(context_parts)

    user_prompt = f"""
IMPORTANT LANGUAGE INSTRUCTION:

Determine the language of this student's question.

STUDENT QUESTION:
{query}

You MUST respond in the same language as the question.
If the question is English, your entire response must be English.
If the question is Swahili, your entire response must be Swahili.

UNIVERSITY CONTEXT:
{context}

Answer the student's question accurately using the context
and the university identity rules.

Do not translate the question.
Do not explain your language choice.
Provide only the answer.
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
            "temperature": 0.1,
            "num_predict": 400
        }
    )

    return response.message.content.strip()
