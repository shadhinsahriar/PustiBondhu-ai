def forecast_next(values: list[float]) -> float:
    n = len(values)
    if n < 2:
        raise ValueError("Need at least two values")
    mean_x, mean_y = (n - 1) / 2, sum(values) / n
    slope = (sum((x - mean_x) * (y - mean_y) for x, y in enumerate(values))
             / sum((x - mean_x) ** 2 for x in range(n)))
    return mean_y + slope * (n - mean_x)
