from ..llm.ollama_client import LLMUnavailable, OllamaClient
from ..llm.prompt_templates import RAG_PROMPT
from ..retrieval.food_retriever import FoodRetriever
from .context_builder import describe


class RagPipeline:
    def __init__(self, retriever=None, client=None):
        self.retriever = retriever or FoodRetriever()
        self.client = client or OllamaClient()

    def ask(self, question: str, k: int = 5) -> dict:
        foods = self.retriever.search(question, k)
        sources = [describe(f) for f in foods]
        if not foods:
            return {"answer": "No matching food records.", "sources": [], "generated": False}
        try:
            answer = self.client.generate(RAG_PROMPT.format(context="\n".join(sources), question=question))
            return {"answer": answer, "sources": sources, "generated": True}
        except LLMUnavailable:
            return {"answer": "Model offline. Showing retrieved records only.", "sources": sources,
                    "generated": False}
