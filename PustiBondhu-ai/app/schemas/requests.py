import datetime as dt
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class Account(BaseModel):
    email: str = Field(pattern=r"^\s*[^@\s]+@[^@\s]+\.[^@\s]+\s*$")
    password: str = Field(min_length=6)
    name: str = ""


class PasswordChange(BaseModel):
    old_password: str
    new_password: str = Field(min_length=6)


class MealIn(BaseModel):
    date: dt.date
    meal: Literal["Breakfast", "Lunch", "Snacks", "Dinner"]
    foodId: str
    grams: float = Field(gt=0)


class ExerciseIn(BaseModel):
    date: dt.date
    time: str | None = None
    exId: str
    name: str
    mins: int = Field(gt=0)
    met: float = Field(gt=0)
    kcal: float = Field(ge=0)


class LifestyleIn(BaseModel):
    waterMl: float | None = Field(None, ge=0)
    steps: int | None = Field(None, ge=0)
    sleepH: float | None = Field(None, ge=0, le=24)
    sleepQuality: int | None = Field(None, ge=0, le=100)
    exerciseMin: int | None = Field(None, ge=0)
    weightKg: float | None = Field(None, gt=0)


class MedicationIn(BaseModel):
    name: str
    dosage: str = ""
    freq: str = ""
    time: str = ""
    notes: str = ""
    takenDates: list[str] = []


class ReportIn(BaseModel):
    title: str
    lab: str = ""
    date: dt.date
    fileName: str | None = None
    rawText: str | None = None
    biomarkers: list[dict] = []


class GoalIn(BaseModel):
    text: str
    need: int = Field(1, ge=1)
    log: dict[str, int] = {}


class ChatIn(BaseModel):
    title: str = "New Conversation"
    updatedAt: str = ""
    messages: list[dict] = []


class FoodIn(BaseModel):
    model_config = ConfigDict(extra="allow")
    record_id: str
    english_name: str
    local_name: str | None = None
    food_group: str | None = None
