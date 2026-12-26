import os

from ..llm.ollama_client import OllamaClient
from ..llm.prompt_templates import VISION_PROMPT
from .image_loader import load_image


def parse_items(reply: str) -> list[str]:
    items = (line.strip(" -*•0123456789.") for line in reply.splitlines())
    return [item for item in items if item]


def extract_foods(path: str, client=None) -> list[str]:
    client = client or OllamaClient()
    model = os.getenv("OLLAMA_VISION_MODEL") or "llava"
    return parse_items(client.generate(VISION_PROMPT, images=[load_image(path)], model=model))
