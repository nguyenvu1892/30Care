import pytest
from httpx import AsyncClient, ASGITransport
from app.models.product import Product
from app.main import app
from app.database import Base, async_engine


# === RED: Model field tests ===

def test_product_model_fields():
    assert hasattr(Product, "id")
    assert hasattr(Product, "name")
    assert hasattr(Product, "brand")
    assert hasattr(Product, "category")
    assert hasattr(Product, "description_short")
    assert hasattr(Product, "ingredients_key")
    assert hasattr(Product, "how_to_use")
    assert hasattr(Product, "warnings")
    assert hasattr(Product, "image_url")
    assert hasattr(Product, "price_range")
    assert hasattr(Product, "tags")
    assert hasattr(Product, "affiliate_links")
    assert hasattr(Product, "status")
    assert hasattr(Product, "source_url")
    assert hasattr(Product, "created_by_ai")
    assert Product.__tablename__ == "products"


# === RED: API endpoint tests ===

@pytest.fixture(autouse=True)
async def setup_database():
    """Create tables before each test, drop after."""
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.mark.asyncio
async def test_list_products_empty():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/products")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_get_product_not_found():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/products/nonexistent-id")
    assert response.status_code == 404
