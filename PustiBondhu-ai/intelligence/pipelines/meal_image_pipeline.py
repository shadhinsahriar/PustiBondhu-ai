from ..retrieval.food_retriever import FoodRetriever
from ..vision.image_extractor import extract_foods
from .context_builder import describe


def analyse_meal(image_path: str, retriever=None, client=None) -> list[dict]:
    retriever = retriever or FoodRetriever()
    results = []
    for item in extract_foods(image_path, client):
        matches = retriever.search(item, k=1)
        results.append({"seen": item, "match": describe(matches[0]) if matches else None})
    return results
