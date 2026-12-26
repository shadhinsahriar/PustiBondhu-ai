import datetime as dt
from sqlalchemy import JSON, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column as col
from ..core.database import Base


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = col(primary_key=True)
    email: Mapped[str] = col(unique=True)
    password_hash: Mapped[str]
    profile: Mapped[dict] = col(JSON, default=dict)
    favorites: Mapped[list] = col(JSON, default=list)


class Food(Base):
    __tablename__ = "foods"
    id: Mapped[str] = col(primary_key=True)
    english_name: Mapped[str]
    local_name: Mapped[str | None]
    food_group: Mapped[str | None]
    data: Mapped[dict] = col(JSON)


class Owned:
    id: Mapped[int] = col(primary_key=True)
    user_id: Mapped[int] = col(ForeignKey("users.id"), index=True)


class MealLog(Owned, Base):
    __tablename__ = "meal_logs"
    date: Mapped[dt.date]
    meal: Mapped[str]
    foodId: Mapped[str] = col(ForeignKey("foods.id"))
    grams: Mapped[float]


class ExerciseLog(Owned, Base):
    __tablename__ = "exercise_logs"
    date: Mapped[dt.date]
    time: Mapped[str | None]
    exId: Mapped[str]
    name: Mapped[str]
    mins: Mapped[int]
    met: Mapped[float]
    kcal: Mapped[float]


class LifestyleLog(Owned, Base):
    __tablename__ = "lifestyle_logs"
    __table_args__ = (UniqueConstraint("user_id", "date"),)
    date: Mapped[dt.date]
    waterMl: Mapped[float | None]
    steps: Mapped[int | None]
    sleepH: Mapped[float | None]
    sleepQuality: Mapped[int | None]
    exerciseMin: Mapped[int | None]
    weightKg: Mapped[float | None]


class Medication(Owned, Base):
    __tablename__ = "medications"
    name: Mapped[str]
    dosage: Mapped[str]
    freq: Mapped[str]
    time: Mapped[str]
    notes: Mapped[str]
    takenDates: Mapped[list] = col(JSON)


class HealthReport(Owned, Base):
    __tablename__ = "health_reports"
    title: Mapped[str]
    lab: Mapped[str]
    date: Mapped[dt.date]
    fileName: Mapped[str | None]
    rawText: Mapped[str | None]
    biomarkers: Mapped[list] = col(JSON)


class Goal(Owned, Base):
    __tablename__ = "goals"
    text: Mapped[str]
    need: Mapped[int]
    log: Mapped[dict] = col(JSON)


class Chat(Owned, Base):
    __tablename__ = "chats"
    title: Mapped[str]
    updatedAt: Mapped[str]
    messages: Mapped[list] = col(JSON)
