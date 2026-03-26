from datetime import datetime
from pydantic import BaseModel


class ProductResponse(BaseModel):
    id: str
    name: str
    brand: str
    category: str
    description_short: str | None
    ingredients_key: list | None
    how_to_use: str | None
    warnings: str | None
    image_url: str | None
    price_range: str | None
    tags: list | None
    affiliate_links: dict | None
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ProductListParams(BaseModel):
    category: str | None = None
    brand: str | None = None
    status: str = "approved"
    page: int = 1
    page_size: int = 20
