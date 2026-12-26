def top_foods(foods, nutrient: str = "protein_g", k: int = 5) -> list:
    known = [f for f in foods if f.nutrients.get(nutrient) is not None]
    return sorted(known, key=lambda f: -f.nutrients[nutrient])[:k]
