
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.services.rag_service import RAGService
from app.routes import chat, documents


@asynccontextmanager
async def lifespan(app: FastAPI):

    # Initialize RAG components once at startup
    app.state.rag_service = RAGService()

    yield

    # Application shutdown
    print("FastAPI application shutting down.")


app = FastAPI(
    title="Nexs AI - Multi-Source Intelligent Knowledge Assistant",
    description="Nexs AI - RAG-powered document question answering API",
    version="1.0.0",
    lifespan=lifespan
)


app.include_router(chat.router)
app.include_router(documents.router)


@app.get("/")
def root():

    return {
        "message": "Multi-Source Knowledge Assistant API",
        "status": "running"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy"
    }
