import json
import google.generativeai as genai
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
        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)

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

        model = genai.GenerativeModel("gemini-2.0-flash")
        image_part = {"mime_type": "image/jpeg", "data": image_bytes}
        response = model.generate_content([prompt, image_part])
        text = response.text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1]
            text = text.rsplit("```", 1)[0]
        return json.loads(text)
