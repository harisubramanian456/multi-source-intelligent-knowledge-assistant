
from fastapi import APIRouter, HTTPException, Request

from app.schemas.chat_schema import (
    ChatRequest,
    ChatResponse
)

router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


@router.post("", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    app_request: Request
):

    rag_service = app_request.app.state.rag_service

    try:

        result = rag_service.ask_question(
            request.question
        )

        return result

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Question answering failed: {str(error)}"
        )
