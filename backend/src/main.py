
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.routes import router


app = FastAPI(
    title="MUST AI Assistance",
    description=(
        "AI-powered university assistant for "
        "Mbeya University of Science and Technology."
    ),
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


app.include_router(
    router,
    prefix="/api/v1",
    tags=["MUST AI Assistant"]
)


@app.get("/")
def root():
    return {
        "message": "Welcome to MUST AI Assistance API",
        "university": "Mbeya University of Science and Technology",
        "status": "running"
    }
