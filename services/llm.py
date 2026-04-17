import json
import os
import re
from typing import Any

from dotenv import load_dotenv
from google import genai
load_dotenv()


def ask_gemini(
    prompt: str,
    model: str = "gemma-4-31b-it",
    response_json_schema: dict[str, Any] | None = None,
) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set.")

    client = genai.Client(api_key=api_key)
    
    if response_json_schema is None:
        response = client.models.generate_content(
            model=model,
            contents=prompt,
        )
    else:
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "response_json_schema": response_json_schema,
            },
    )

    return response.text


def parse_json_response(text: str) -> dict:
    text = text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    text = re.sub(r"^```json\s*", "", text)
    text = re.sub(r"^```\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    text = text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        return json.loads(match.group(0))

    raise ValueError(f"Could not parse valid JSON from model response: {text}")
