from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User, UserProfile
from app.schemas.user import UserProfileRequest, UserProfileResponse

router = APIRouter(prefix="/api/v1/users", tags=["users"])


@router.post("/quiz", response_model=UserProfileResponse, status_code=201)
async def submit_quiz(
    quiz: UserProfileRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(UserProfile).where(UserProfile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()

    if profile:
        for field, value in quiz.model_dump(exclude_unset=True).items():
            setattr(profile, field, value)
    else:
        profile = UserProfile(user_id=current_user.id, **quiz.model_dump())
        db.add(profile)

    await db.commit()
    await db.refresh(profile)
    return profile
