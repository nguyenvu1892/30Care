"""
Skin Analysis Service — Gemini Vision (google-genai SDK)
"""
import json
from google import genai
from google.genai import types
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
        self._client = genai.Client(api_key=settings.GEMINI_API_KEY)

    async def analyze(self, image_bytes: bytes) -> dict:
        """Analyze skin from image bytes using Gemini Vision."""
        return await self._call_gemini(image_bytes)

    async def _call_gemini(self, image_bytes: bytes) -> dict:
        """Call Gemini Vision API with the image."""
        image_part = types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg")
        text_part = types.Part(text=SKIN_ANALYSIS_PROMPT)

        response = self._client.models.generate_content(
            model="gemini-2.0-flash",
            contents=[types.Content(role="user", parts=[text_part, image_part])],
        )

        text = response.text.strip()
        # Strip markdown code blocks if present
        if text.startswith("```"):
            text = text.split("\n", 1)[1]
            text = text.rsplit("```", 1)[0]
        return json.loads(text)
