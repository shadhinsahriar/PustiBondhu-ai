import csv
from dataclasses import dataclass
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "Food-db.csv"
NUTRIENTS = ("energy_kcal", "protein_g", "fat_g", "carbohydrate_g", "fiber_g", "iron_mg", "calcium_mg")


@dataclass(frozen=True)
class FoodRecord:
    record_id: str
    english_name: str
    local_name: str
    food_group: str
    nutrients: dict


def _number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def load_foods(path: Path = DATA_FILE) -> list[FoodRecord]:
    with open(path, encoding="utf-8-sig", newline="") as handle:
        return [FoodRecord(r["record_id"], r["english_name"], r.get("local_name") or "",
                           r.get("food_group") or "", {n: _number(r.get(n)) for n in NUTRIENTS})
                for r in csv.DictReader(handle)]
