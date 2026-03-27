"""
Progress Comparison Service — Gemini Vision (google-genai SDK)
"""
import json
from google import genai
from google.genai import types
from app.config import get_settings


COMPARE_PROMPT = """
Compare these two facial photos taken at different times for a skincare progress analysis.
Photo 1 is the older photo, Photo 2 is the newer photo.
Return ONLY valid JSON (no markdown, no code blocks):
{
  "improvement_score": -100 to 100,
  "changes": ["change 1", "change 2"],
  "tips": ["tip 1", "tip 2"]
}
"""


class ProgressService:
    def __init__(self):
        settings = get_settings()
        self._client = genai.Client(api_key=settings.GEMINI_API_KEY)

    async def compare(self, old_image: bytes, new_image: bytes) -> dict:
        """Compare two progress photos using Gemini Vision."""
        return await self._call_gemini_compare(old_image, new_image)

    async def _call_gemini_compare(
        self, old_image: bytes, new_image: bytes
    ) -> dict:
        old_part = types.Part.from_bytes(data=old_image, mime_type="image/jpeg")
        new_part = types.Part.from_bytes(data=new_image, mime_type="image/jpeg")
        text_part = types.Part(text=COMPARE_PROMPT)

        response = self._client.models.generate_content(
            model="gemini-2.0-flash",
            contents=[types.Content(role="user", parts=[text_part, old_part, new_part])],
        )
        text = response.text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1]
            text = text.rsplit("```", 1)[0]
        return json.loads(text)
