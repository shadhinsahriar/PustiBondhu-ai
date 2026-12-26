import datetime as dt
from sqlalchemy import select
from ..models import *

NUTRIENTS = {"kcal": "energy_kcal", "prot": "protein_g", "carb": "carbohydrate_g", "fat": "fat_g", "fiber": "fiber_g"}
OWNED = [MealLog, ExerciseLog, LifestyleLog, Medication, HealthReport, Goal, Chat]


def row(obj) -> dict:
    return {c.name: getattr(obj, c.name) for c in obj.__table__.columns if c.name != "user_id"}


def rows(db, model, user, start=None, end=None):
    q = select(model).where(model.user_id == user.id)
    if start:
        q = q.where(model.date >= start)
    if end:
        q = q.where(model.date <= end)
    return db.scalars(q.order_by(model.id)).all()


def nutrition(food, grams):
    out = {}
    for short, column in NUTRIENTS.items():
        try:
            out[short] = round(float(food.data.get(column)) * grams / 100, 2)
        except (TypeError, ValueError, AttributeError):
            out[short] = None
    return out


def meals(db, user, start=None, end=None):
    result = []
    for m in rows(db, MealLog, user, start, end):
        food = db.get(Food, m.foodId)
        result.append({**row(m), "foodName": food.english_name if food else None, **nutrition(food, m.grams)})
    return result


def summary(db, user, period="daily", date=None):
    date = date or dt.date.today()
    start, end = date, date
    if period == "weekly":
        start = date - dt.timedelta(days=6)
    elif period == "monthly":
        start = date - dt.timedelta(days=29)
    elif period == "overall":
        start = end = None

    days = {}

    def day(d):
        return days.setdefault(d, {"date": d, **dict.fromkeys(NUTRIENTS, 0), "burned": 0, "workoutMin": 0,
                                   "waterMl": None, "steps": None, "sleepH": None, "weightKg": None,
                                   "missingNutrition": 0})

    for m in meals(db, user, start, end):
        d = day(m["date"])
        d["missingNutrition"] += m["kcal"] is None
        for n in NUTRIENTS:
            d[n] = round(d[n] + (m[n] or 0), 2)
    for e in rows(db, ExerciseLog, user, start, end):
        d = day(e.date)
        d["burned"] += e.kcal
        d["workoutMin"] += e.mins
    for x in rows(db, LifestyleLog, user, start, end):
        day(x.date).update(waterMl=x.waterMl, steps=x.steps, sleepH=x.sleepH, weightKg=x.weightKg)
    if start:
        for i in range((end - start).days + 1):
            day(start + dt.timedelta(days=i))

    series = [days[d] for d in sorted(days)]
    keys = [*NUTRIENTS, "burned", "workoutMin", "waterMl", "steps", "sleepH"]
    totals = {k: round(sum(d[k] or 0 for d in series), 2) for k in keys}
    averages = {}
    for k in keys:
        values = [d[k] for d in series if d[k]]
        averages[k] = round(sum(values) / len(values), 2) if values else None
    return {"period": period, "from": start, "to": end, "targets": user.profile.get("targets", {}),
            "totals": totals, "averages": averages, "days": series}
