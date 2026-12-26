import datetime as dt
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import delete
from ..core.auth import current_user
from ..core.database import get_db
from ..models import *
from ..schemas import *
from ..services import row, rows

router = APIRouter(tags=["sync"])


class LifeDay(LifestyleIn):
    date: dt.date


class State(BaseModel):
    profile: dict
    favorites: list[str] = []
    meals: list[MealIn] = []
    exercises: list[ExerciseIn] = []
    lifestyle: list[LifeDay] = []
    medications: list[MedicationIn] = []
    reports: list[ReportIn] = []
    goals: list[GoalIn] = []
    chats: list[ChatIn] = []


TABLES = {"meals": MealLog, "exercises": ExerciseLog, "lifestyle": LifestyleLog, "medications": Medication,
          "reports": HealthReport, "goals": Goal, "chats": Chat}


@router.get("/sync")
def load(user=Depends(current_user), db=Depends(get_db)):
    return {"profile": user.profile, "favorites": user.favorites,
            **{k: [row(r) for r in rows(db, m, user)] for k, m in TABLES.items()}}


@router.put("/sync", status_code=204)
def save(state: State, user=Depends(current_user), db=Depends(get_db)):
    user.profile = {**state.profile, "email": user.email}
    user.favorites = state.favorites
    for key, model in TABLES.items():
        db.execute(delete(model).where(model.user_id == user.id))
        db.add_all(model(user_id=user.id, **item.model_dump()) for item in getattr(state, key))
    db.commit()
