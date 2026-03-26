from datetime import datetime
from pydantic import BaseModel


class RoutineResponse(BaseModel):
    id: str
    name: str
    description: str | None
    steps: dict | None
    time_of_day: str
    skin_types: list | None
    tags: list | None
    is_premium: bool
    image_url: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
