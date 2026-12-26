def hit_rate(retriever, k: int = 5, sample: int = 100) -> float:
    step = max(len(retriever.foods) // sample, 1)
    cases = retriever.foods[::step][:sample]
    hits = sum(any(r.english_name == food.english_name for r in retriever.search(food.english_name, k))
               for food in cases)
    return hits / max(len(cases), 1)
