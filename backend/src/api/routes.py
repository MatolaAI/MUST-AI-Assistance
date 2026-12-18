
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from src.retrieval.retriever import retrieve_documents
from src.llm.generator import generate_answer


router = APIRouter()


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=4, ge=1, le=8)


@router.get("/health")
def health():
    return {
        "status": "online",
        "service": "MUST AI Assistance"
    }


@router.post("/chat")
def chat(request: ChatRequest):
    try:
        question = request.question.strip()

        if not question:
            raise HTTPException(
                status_code=400,
                detail="Question cannot be empty."
            )

        retrieved_chunks = retrieve_documents(
            question,
            top_k=request.top_k
        )

        answer = generate_answer(
            question,
            retrieved_chunks
        )

        sources = []

        seen = set()

        for chunk in retrieved_chunks:
            key = (chunk["source"], chunk["page"])

            if key not in seen:
                seen.add(key)

                sources.append({
                    "document": chunk["source"],
                    "page": chunk["page"],
                    "relevance": round(chunk["score"], 4)
                })

        return {
            "success": True,
            "question": question,
            "answer": answer,
            "sources": sources
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
