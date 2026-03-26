from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.routine import Routine
from app.schemas.routine import RoutineResponse

router = APIRouter(prefix="/api/v1/routines", tags=["routines"])


@router.get("", response_model=list[RoutineResponse])
async def list_routines(
    time_of_day: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    query = select(Routine)
    if time_of_day:
        query = query.where(Routine.time_of_day == time_of_day)
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{routine_id}", response_model=RoutineResponse)
async def get_routine(routine_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Routine).where(Routine.id == routine_id))
    routine = result.scalar_one_or_none()
    if not routine:
        raise HTTPException(status_code=404, detail="Routine not found")
    return routine
