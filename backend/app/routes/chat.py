from fastapi import APIRouter, HTTPException

from app.database.database import SessionLocal
from app.schemas.schemas import ChatRequest
from app.services.chat_service import ChatService


router = APIRouter(
    prefix="/api/chat",
    tags=["Chat"],
)


@router.post("")
def chat(request: ChatRequest):

    db = SessionLocal()

    try:

        service = ChatService(db)

        result = service.ask(
            request.question
        )

        if not result.get("success", False):

            return result

        return result

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )

    finally:

        db.close()