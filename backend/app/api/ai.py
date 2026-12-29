from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.common.response import Response
from app.service import ai_service, agent_service
from app.schemas.ai import ChatRequest, ChatMessage
from app.models.user import User
from app.dependencies.auth import get_current_user
import json

router = APIRouter(prefix="/ai", tags=["AI相关的API"])


# @router.post("/chat")
# def chat(
#     data: ChatRequest,
#     current_user: User = Depends(get_current_user),
#     db: Session = Depends(get_db),
# ):
#     """大模型对话的接口"""
#     content = agent_service.run_agent(db, current_user, data)
#     return Response.success(
#         data=ChatMessage(role="assistant", content=content).model_dump()
#     )


@router.post("/chat/stream")
async def chat_stream(
    data: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """大模型对话流式输出的接口"""

    async def event_gen():
        content = agent_service.stream_agent(db, current_user, data)
        async for event in content:
            yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        event_gen(),
        media_type="text/event-stream",  # 告诉浏览器这是SSE流
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # Nginx避免整段吐出去
        },
    )
