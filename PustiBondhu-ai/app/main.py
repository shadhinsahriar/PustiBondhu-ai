import csv, datetime as dt, os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal
from fastapi import Body, Depends, FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError
from sqlalchemy import delete, func, or_, select
from .core.auth import check_password, current_user, hash_password, make_token
from .core.database import Base, Session, engine, get_db
from .models import *
from .schemas import *
from .services import OWNED, row, rows, summary

CSV = Path(__file__).parent.parent / "data" / "Food-db.csv"
ADMINS = {e.strip().lower() for e in os.getenv("ADMIN_EMAILS", "").split(",") if e.strip()}


def food_values(data: dict) -> dict:
    return {"english_name": data["english_name"], "local_name": data.get("local_name"),
            "food_group": data.get("food_group"), "data": data}


@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)
    if engine.dialect.name == "postgresql":
        with engine.begin() as con:
            for table in Base.metadata.tables:
                con.exec_driver_sql(f'ALTER TABLE "{table}" ENABLE ROW LEVEL SECURITY')
    with Session() as db:
        if not db.scalar(select(func.count()).select_from(Food)):
            with open(CSV, encoding="utf-8-sig", newline="") as f:
                for r in csv.DictReader(f):
                    db.add(Food(id=r["record_id"], **food_values(r)))
            db.commit()
    yield


app = FastAPI(title="Pushtibondhu API", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.post("/auth/signup", status_code=201)
def signup(body: Account, db=Depends(get_db)):
    email = body.email.strip().lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "Email already registered")
    user = User(email=email, password_hash=hash_password(body.password), profile={"name": body.name, "email": email})
    db.add(user)
    db.commit()
    return {"access_token": make_token(user), "token_type": "bearer"}


@app.post("/auth/login")
def login(body: Account, db=Depends(get_db)):
    user = db.scalar(select(User).where(User.email == body.email.strip().lower()))
    if not user or not check_password(body.password, user.password_hash):
        raise HTTPException(401, "Wrong email or password")
    return {"access_token": make_token(user), "token_type": "bearer"}


@app.get("/me")
def me(user=Depends(current_user)):
    return {"id": user.id, "email": user.email, "profile": user.profile, "favorites": user.favorites}


@app.patch("/me/profile")
def update_profile(changes: dict = Body(...), user=Depends(current_user), db=Depends(get_db)):
    changes.pop("email", None)
    changes.pop("medications", None)
    user.profile = {**user.profile, **changes}
    db.commit()
    return user.profile


@app.put("/me/password")
def change_password(body: PasswordChange, user=Depends(current_user), db=Depends(get_db)):
    if not check_password(body.old_password, user.password_hash):
        raise HTTPException(400, "Old password is wrong")
    user.password_hash = hash_password(body.new_password)
    db.commit()
    return {"access_token": make_token(user), "token_type": "bearer"}


@app.put("/me/favorites")
def set_favorites(food_ids: list[str], user=Depends(current_user), db=Depends(get_db)):
    user.favorites = list(dict.fromkeys(food_ids))
    db.commit()
    return user.favorites


@app.delete("/me", status_code=204)
def delete_account(user=Depends(current_user), db=Depends(get_db)):
    for model in OWNED:
        db.execute(delete(model).where(model.user_id == user.id))
    db.delete(user)
    db.commit()


def crud(path, model, schema):
    def own(item_id, user, db):
        item = db.get(model, item_id)
        if not item or item.user_id != user.id:
            raise HTTPException(404, "Not found")
        return item

    def check(data, db):
        if model is MealLog and not db.get(Food, data["foodId"]):
            raise HTTPException(422, "Unknown foodId")

    def list_items(user=Depends(current_user), db=Depends(get_db)):
        return [row(r) for r in rows(db, model, user)]

    def add(body: schema, user=Depends(current_user), db=Depends(get_db)):
        data = body.model_dump()
        check(data, db)
        item = model(user_id=user.id, **data)
        db.add(item)
        db.commit()
        return row(item)

    def edit(item_id: int, changes: dict = Body(...), user=Depends(current_user), db=Depends(get_db)):
        item = own(item_id, user, db)
        try:
            data = schema.model_validate({**row(item), **changes}).model_dump()
        except ValidationError as e:
            raise RequestValidationError(e.errors())
        check(data, db)
        for k, v in data.items():
            setattr(item, k, v)
        db.commit()
        return row(item)

    def remove(item_id: int, user=Depends(current_user), db=Depends(get_db)):
        db.delete(own(item_id, user, db))
        db.commit()

    tag = [path.strip("/")]
    app.get(path, tags=tag)(list_items)
    app.post(path, status_code=201, tags=tag)(add)
    app.patch(path + "/{item_id}", tags=tag)(edit)
    app.delete(path + "/{item_id}", status_code=204, tags=tag)(remove)


for args in [("/meals", MealLog, MealIn), ("/exercises", ExerciseLog, ExerciseIn),
             ("/medications", Medication, MedicationIn), ("/reports", HealthReport, ReportIn),
             ("/goals", Goal, GoalIn), ("/chats", Chat, ChatIn)]:
    crud(*args)


@app.get("/lifestyle")
def list_lifestyle(user=Depends(current_user), db=Depends(get_db)):
    return [row(r) for r in rows(db, LifestyleLog, user)]


@app.put("/lifestyle/{date}")
def save_lifestyle(date: dt.date, body: LifestyleIn, user=Depends(current_user), db=Depends(get_db)):
    item = db.scalar(select(LifestyleLog).where(LifestyleLog.user_id == user.id, LifestyleLog.date == date))
    if not item:
        item = LifestyleLog(user_id=user.id, date=date)
        db.add(item)
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(item, k, v)
    if body.weightKg:
        user.profile = {**user.profile, "weightKg": body.weightKg}
    db.commit()
    return row(item)


@app.get("/summary")
def get_summary(period: Literal["daily", "weekly", "monthly", "overall"] = "daily",
                date: dt.date | None = None, user=Depends(current_user), db=Depends(get_db)):
    return summary(db, user, period, date)


def admin(user=Depends(current_user)):
    if user.email not in ADMINS:
        raise HTTPException(403, "Admin only")


@app.get("/foods")
def list_foods(q: str = "", limit: int = 50, offset: int = 0, db=Depends(get_db)):
    query = select(Food).where(or_(Food.english_name.icontains(q), Food.local_name.icontains(q)))
    return [{"id": f.id, **f.data} for f in db.scalars(query.order_by(Food.id).limit(limit).offset(offset))]


@app.get("/foods/{food_id}")
def get_food(food_id: str, db=Depends(get_db)):
    food = db.get(Food, food_id)
    if not food:
        raise HTTPException(404, "Food not found")
    return {"id": food.id, **food.data}


@app.post("/foods", status_code=201, dependencies=[Depends(admin)])
def add_food(body: FoodIn, db=Depends(get_db)):
    if db.get(Food, body.record_id):
        raise HTTPException(409, "record_id already exists")
    db.add(Food(id=body.record_id, **food_values(body.model_dump())))
    db.commit()
    return body


@app.put("/foods/{food_id}", dependencies=[Depends(admin)])
def edit_food(food_id: str, body: FoodIn, db=Depends(get_db)):
    food = db.get(Food, food_id)
    if not food:
        raise HTTPException(404, "Food not found")
    data = {**food.data, **body.model_dump(exclude_unset=True), "record_id": food_id}
    for k, v in food_values(data).items():
        setattr(food, k, v)
    db.commit()
    return data


@app.delete("/foods/{food_id}", status_code=204, dependencies=[Depends(admin)])
def delete_food(food_id: str, db=Depends(get_db)):
    food = db.get(Food, food_id)
    if not food:
        raise HTTPException(404, "Food not found")
    if db.scalar(select(MealLog).where(MealLog.foodId == food_id)):
        raise HTTPException(409, "Food is used in meal logs")
    db.delete(food)
    db.commit()


from fastapi.responses import FileResponse
from .routers.sync import router as sync_router

app.include_router(sync_router)


@app.get("/", include_in_schema=False)
def page():
    return FileResponse(Path(__file__).parent.parent / "frontend" / "index.html")
