import json
import os
import urllib.request


class LLMUnavailable(RuntimeError):
    pass


class OllamaClient:
    def __init__(self, host: str | None = None, model: str | None = None):
        self.host = (host or os.getenv("OLLAMA_HOST") or "http://127.0.0.1:11434").rstrip("/")
        self.model = model or os.getenv("OLLAMA_MODEL") or "llama3.2"

    def generate(self, prompt: str, images: list[str] | None = None, model: str | None = None) -> str:
        payload = {"model": model or self.model, "prompt": prompt, "stream": False}
        if images:
            payload["images"] = images
        request = urllib.request.Request(f"{self.host}/api/generate", json.dumps(payload).encode(),
                                         {"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                return json.load(response)["response"].strip()
        except (OSError, KeyError, ValueError) as error:
            raise LLMUnavailable(f"Ollama request failed: {error}") from error
