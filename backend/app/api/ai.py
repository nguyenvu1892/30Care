import base64
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.skin_analysis import SkinAnalysis, ProgressPhoto
from app.schemas.ai import SkinAnalysisResponse, SkinAnalysisResult, ProgressPhotoResponse
from app.services.ai_skin import SkinAnalysisService

router = APIRouter(prefix="/api/v1/ai", tags=["ai"])


@router.post("/skin-analysis", response_model=SkinAnalysisResult, status_code=200)
async def analyze_skin(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    image_bytes = await file.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Empty file")

    service = SkinAnalysisService()
    try:
        result = await service.analyze(image_bytes)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI analysis failed: {str(e)}")

    analysis = SkinAnalysis(
        user_id=current_user.id,
        image_url=f"data:image/jpeg;base64,{base64.b64encode(image_bytes[:100]).decode()}...",
        skin_type=result.get("skin_type"),
        skin_score=result.get("skin_score"),
        concerns=result.get("concerns"),
        recommendations={"items": result.get("recommendations", [])},
        raw_analysis=result,
    )
    db.add(analysis)
    await db.commit()
    return result


@router.get("/skin-analysis/history", response_model=list[SkinAnalysisResponse])
async def get_skin_history(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(SkinAnalysis)
        .where(SkinAnalysis.user_id == current_user.id)
        .order_by(SkinAnalysis.created_at.desc())
        .limit(20)
    )
    return result.scalars().all()


@router.post("/progress/photo", response_model=ProgressPhotoResponse, status_code=201)
async def upload_progress_photo(
    file: UploadFile = File(...),
    category: str = Query("front"),
    notes: str | None = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    image_bytes = await file.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Empty file")

    photo = ProgressPhoto(
        user_id=current_user.id,
        image_url=f"data:image/jpeg;base64,{base64.b64encode(image_bytes[:100]).decode()}...",
        category=category,
        notes=notes,
    )
    db.add(photo)
    await db.commit()
    await db.refresh(photo)
    return photo


@router.get("/progress/timeline", response_model=list[ProgressPhotoResponse])
async def get_progress_timeline(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(ProgressPhoto)
        .where(ProgressPhoto.user_id == current_user.id)
        .order_by(ProgressPhoto.taken_at.desc())
        .limit(50)
    )
    return result.scalars().all()

