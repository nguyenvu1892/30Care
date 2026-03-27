"""
Ingredient Scanner Service — Gemini OCR (google-genai SDK)
"""
import json
from google import genai
from google.genai import types
from app.config import get_settings


INGREDIENT_PROMPT = """
Read the ingredient list from this product label image.
The user's skin type is: {skin_type}. Concerns: {concerns}.

Return ONLY valid JSON (no markdown, no code blocks):
{{
  "product_name": "detected product name or null",
  "ingredients": ["ingredient1", "ingredient2", ...],
  "analysis": {{
    "good_for_you": [{{"name": "Niacinamide", "benefit": "Brightening, pore minimizing"}}],
    "caution": [{{"name": "Fragrance", "risk": "May irritate sensitive skin"}}],
    "harmful": [{{"name": "Parabens", "risk": "Potential hormone disruption"}}]
  }},
  "overall_rating": "A|B|C|D|F",
  "verdict": "summary verdict for user"
}}
"""


class IngredientScannerService:
    def __init__(self):
        settings = get_settings()
        self._client = genai.Client(api_key=settings.GEMINI_API_KEY)

    async def scan(
        self,
        image_bytes: bytes,
        skin_type: str = "unknown",
        concerns: list[str] | None = None,
    ) -> dict:
        """Scan product label and analyze ingredients."""
        return await self._call_gemini_scan(image_bytes, skin_type, concerns)

    async def _call_gemini_scan(
        self,
        image_bytes: bytes,
        skin_type: str = "unknown",
        concerns: list[str] | None = None,
    ) -> dict:
        concern_str = ", ".join(concerns) if concerns else "none specified"
        prompt = INGREDIENT_PROMPT.format(skin_type=skin_type, concerns=concern_str)

        image_part = types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg")
        text_part = types.Part(text=prompt)

        response = self._client.models.generate_content(
            model="gemini-2.0-flash",
            contents=[types.Content(role="user", parts=[text_part, image_part])],
        )
        text = response.text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1]
            text = text.rsplit("```", 1)[0]
        return json.loads(text)
