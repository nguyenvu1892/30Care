from datetime import datetime
from pydantic import BaseModel


class SkinAnalysisResponse(BaseModel):
    id: str
    skin_type: str | None
    skin_score: int | None
    concerns: dict | None
    recommendations: dict | None
    created_at: datetime

    model_config = {"from_attributes": True}


class SkinAnalysisResult(BaseModel):
    skin_type: str
    skin_score: int
    concerns: dict
    age_estimate: str
    recommendations: list[str]


class IngredientAnalysisResult(BaseModel):
    product_name: str | None
    ingredients: list[str]
    analysis: dict
    overall_rating: str
    verdict: str


class ProgressPhotoResponse(BaseModel):
    id: str
    image_url: str
    category: str
    notes: str | None
    skin_score: int | None
    ai_comparison: dict | None
    taken_at: datetime

    model_config = {"from_attributes": True}
