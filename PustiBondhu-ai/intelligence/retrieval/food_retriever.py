from ..knowledge.food_repository import FoodRecord, load_foods
from .bm25_index import BM25Index


class FoodRetriever:
    def __init__(self, foods: list[FoodRecord] | None = None):
        self.foods = load_foods() if foods is None else foods
        self.index = BM25Index([f"{f.english_name} {f.local_name} {f.food_group}" for f in self.foods])

    def search(self, query: str, k: int = 5) -> list[FoodRecord]:
        return [self.foods[i] for i, _ in self.index.search(query, k)]
