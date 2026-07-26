from google import genai

from app.core.config import settings


class DocumentParser:
    def __init__(self):
        self.client = genai.Client(api_key=settings.vision_api_key)

    def parse(self, text: str) -> dict:
        prompt = f"""
You are a document understanding AI.

Extract the following from the OCR text.

Return ONLY valid JSON.

{{
  "document_type":"",
  "summary":"",
  "entities":[],
  "dates":[],
  "amounts":[],
  "emails":[],
  "phones":[],
  "addresses":[]
}}

OCR TEXT:

{text}
"""

        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )

        return response.text