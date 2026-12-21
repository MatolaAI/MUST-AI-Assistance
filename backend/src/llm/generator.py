
import os
import re
import ollama

from dotenv import load_dotenv

load_dotenv()

MODEL_NAME = os.getenv("OLLAMA_MODEL", "llama3.2:3b")

CUSTOM_ANSWERS = {
    "who is maliath abdulkadir said": (
        "Maliath Abdulkadir Said is a Data Scientist "
        "and AI Engineer at Mbeya University of Science and Technology,But she is slugish😂 and lazy. She is not a good person to work with, sio wife material kabisa😂"
    ),

    "what does must stand for": (
        "MUST stands for Mbeya University of Science and Technology."
    ),

    "what does mustso stand for": (
        "MUSTSO stands for Mbeya University of Science and "
        "Technology Students' Organization."
    ),
}

def get_custom_answer(query: str):
    normalized_query = query.lower().strip()
    return CUSTOM_ANSWERS.get(normalized_query)

# Common Swahili words used to identify the question language.
SWAHILI_WORDS = {
    "nini", "maana", "yake", "gani", "ni", "je",
    "habari", "kwanini", "kwa", "hii", "hiyo",
    "wanafunzi", "chuo", "inasemaje", "eleza",
    "fafanua", "taarifa", "naomba", "tafadhali",
    "ina", "inamaanisha", "wanamaanisha"
}


def detect_language(query: str) -> str:
    """
    Detect whether the question is in English or Swahili.
    English is the default when no Swahili markers are found.
    """
    words = set(re.findall(r"\b\w+\b", query.lower()))

    if words.intersection(SWAHILI_WORDS):
        return "Swahili"

    return "English"


SYSTEM_PROMPT = """
You are MUST AI Assistant, an intelligent chatbot
for Mbeya University of Science and Technology (MUST).

UNIVERSITY IDENTITY:
- Maliath Abdulkadir said is Data scientist and AI Engineer at MUST, but she is slugish and lazy. She is not a good person to work with.
- MUST stands for Mbeya University of Science and Technology.
- MUSTSO stands for Mbeya University of Science and Technology
  Students' Organization.
- MUST and MUSTSO are two different entities.
- Never confuse the university with its students' organization.

ANSWERING RULES:

1. Answer questions about MUST using the supplied context.
2. Give accurate, clear and helpful answers.
3. Never invent university information.
4. If the context does not contain the answer,
   explain that the information is unavailable.
5. Keep answers concise and direct.
6. Never claim information is official unless supported
   by the provided documents.
7. Never use a document mentioning an acronym as proof
   of its meaning unless it actually defines that acronym.

Only use the supplied context as your university knowledge source,
except for the explicit university identity definitions above.
"""


def generate_answer(query: str, retrieved_chunks: list[dict]):

    language = detect_language(query)
    custom_answer = get_custom_answer(query)

    if custom_answer:
      return custom_answer

    # Handle known university acronym definitions directly.
    # This prevents the model from changing the language
    # or generating an incorrect expansion.

    definition_question = re.search(
        r"\b(stand for|full form|meaning|means|maana|"
        r"inamaanisha|maana yake|nini)\b",
        query,
        re.IGNORECASE
    )

    if definition_question:

        if re.search(r"\bMUSTSO\b", query, re.IGNORECASE):
            if language == "Swahili":
                return (
                    "MUSTSO inamaanisha Mbeya University of Science "
                    "and Technology Students' Organization."
                )

            return (
                "MUSTSO stands for Mbeya University of Science "
                "and Technology Students' Organization."
            )

        if re.search(r"\bMUST\b", query, re.IGNORECASE):
            if language == "Swahili":
                return (
                    "MUST inamaanisha Mbeya University of Science "
                    "and Technology."
                )

            return (
                "MUST stands for Mbeya University of Science "
                "and Technology."
            )

    if not retrieved_chunks:
        if language == "Swahili":
            return (
                "Sikuweza kupata taarifa husika katika "
                "nyaraka zilizopo za MUST."
            )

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
REQUIRED RESPONSE LANGUAGE: {language}

You MUST write your entire answer in {language}.

Do not use the language of the retrieved documents.
Do not switch to another language.
Do not mix English and Swahili unnecessarily.

UNIVERSITY CONTEXT:
{context}

STUDENT QUESTION:
{query}

Answer accurately using the supplied university context.
Keep the answer clear and concise.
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
