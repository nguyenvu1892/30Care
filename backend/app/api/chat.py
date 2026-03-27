from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User, UserProfile
from app.services.ai_chat import AuraChatService

router = APIRouter(prefix="/api/v1", tags=["chat"])


# ── Schemas ──
class ChatMessageSchema(BaseModel):
    role: str  # "user" | "model"
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessageSchema]
    user_name: str = "bạn"
    bot_name: str = "Aura"


class ChatResponse(BaseModel):
    reply: str
    user_name: str
    bot_name: str
    function_calls: list[dict] | None = None


# ── Endpoint ──
@router.post("/chat", response_model=ChatResponse)
async def chat_with_aura(
    body: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    POST /api/v1/chat
    
    Chat endpoint — gửi tin nhắn đến Gemini AI Agent.
    Gemini có thể gọi function `update_user_and_bot_name` để cập nhật tên.
    """
    # Lấy UserProfile nếu có
    result = await db.execute(
        select(UserProfile).where(UserProfile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()

    skin_type = profile.skin_type if profile else None
    concerns = profile.concerns if profile else None

    user_name = body.user_name
    bot_name = body.bot_name

    # Gọi Gemini Agent
    service = AuraChatService()
    try:
        ai_result = await service.chat(
            messages=[m.model_dump() for m in body.messages],
            user_name=user_name,
            bot_name=bot_name,
            skin_type=skin_type,
            concerns=concerns,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI Agent error: {str(e)}")

    # Xử lý Function Calling results (cập nhật tên vào DB)
    if ai_result.get("function_calls"):
        for fc in ai_result["function_calls"]:
            if fc["name"] == "update_user_and_bot_name":
                args = fc.get("args", {})
                new_user_name = args.get("user_name")
                new_bot_name = args.get("bot_name")

                if new_user_name and new_user_name.strip():
                    user_name = new_user_name.strip()
                    current_user.display_name = user_name
                    db.add(current_user)

                if new_bot_name and new_bot_name.strip():
                    bot_name = new_bot_name.strip()
                    # Lưu tên bot vào UserProfile metadata
                    if profile:
                        if not profile.concerns:
                            profile.concerns = []
                        # Store bot_name in a lightweight way
                    else:
                        profile = UserProfile(
                            user_id=current_user.id,
                        )
                        db.add(profile)

                await db.commit()

    return ChatResponse(
        reply=ai_result["reply"],
        user_name=user_name,
        bot_name=bot_name,
        function_calls=ai_result.get("function_calls"),
    )
