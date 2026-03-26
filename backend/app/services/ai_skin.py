import json
import google.generativeai as genai
from app.config import get_settings


SKIN_ANALYSIS_PROMPT = """
Analyze this facial photo as a professional dermatologist. Return ONLY valid JSON (no markdown, no code blocks):
{
  "skin_type": "oily|dry|combination|normal|sensitive",
  "skin_score": 0-100,
  "concerns": {
    "acne": 0.0-1.0,
    "wrinkles": 0.0-1.0,
    "dark_spots": 0.0-1.0,
    "pores": 0.0-1.0,
    "redness": 0.0-1.0,
    "dryness": 0.0-1.0,
    "oiliness": 0.0-1.0,
    "dark_circles": 0.0-1.0
  },
  "age_estimate": "20-25",
  "recommendations": [
    "recommendation 1",
    "recommendation 2",
    "recommendation 3"
  ]
}
"""


class SkinAnalysisService:
    def __init__(self):
        settings = get_settings()
        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)

    async def analyze(self, image_bytes: bytes) -> dict:
        """Analyze skin from image bytes using Gemini Vision."""
        return await self._call_gemini(image_bytes)

    async def _call_gemini(self, image_bytes: bytes) -> dict:
        """Call Gemini Vision API with the image."""
        model = genai.GenerativeModel("gemini-2.0-flash")
        image_part = {"mime_type": "image/jpeg", "data": image_bytes}
        response = model.generate_content([SKIN_ANALYSIS_PROMPT, image_part])
        text = response.text.strip()
        # Strip markdown code blocks if present
        if text.startswith("```"):
            text = text.split("\n", 1)[1]
            text = text.rsplit("```", 1)[0]
        return json.loads(text)
