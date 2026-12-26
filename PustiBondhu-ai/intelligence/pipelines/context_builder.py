def describe(food) -> str:
    local = f" ({food.local_name})" if food.local_name else ""
    values = ", ".join(f"{name}={value}" for name, value in food.nutrients.items() if value is not None)
    return f"[{food.record_id}] {food.english_name}{local}: {values or 'not analysed'}"
