import uuid
from datetime import datetime
from sqlalchemy import String, Text, DateTime, JSON, Boolean, func
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class Product(Base):
    __tablename__ = "products"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    name: Mapped[str] = mapped_column(String(300), nullable=False, index=True)
    brand: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    description_short: Mapped[str | None] = mapped_column(Text)
    ingredients_key: Mapped[list | None] = mapped_column(JSON)
    how_to_use: Mapped[str | None] = mapped_column(Text)
    warnings: Mapped[str | None] = mapped_column(Text)
    image_url: Mapped[str | None] = mapped_column(Text)
    price_range: Mapped[str | None] = mapped_column(String(50))
    tags: Mapped[list | None] = mapped_column(JSON)
    affiliate_links: Mapped[dict | None] = mapped_column(JSON, default={})
    status: Mapped[str] = mapped_column(
        String(20), default="draft", server_default="draft"
    )
    source_url: Mapped[str | None] = mapped_column(Text)
    created_by_ai: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default="0"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
