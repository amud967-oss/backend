import os
from fastapi import FastAPI, HTTPException
from sqlmodel import Field, Session, SQLModel, create_engine, select
from fastapi.middleware.cors import CORSMiddleware

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:Dave%2F234@localhost:5432/myapp")

if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgres://", 1)
engine = create_engine(DATABASE_URL)

class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    school: str

class UserCreate(SQLModel):
    name: str
    school: str

SQLModel.metadata.create_all(engine)
app = FastAPI()

@app.post("/users")
def create_user(user: UserCreate):
    with Session(engine) as session:
        new_user = User(name=user.name, school=user.school)
        session.add(new_user)
        session.commit()
        session.refresh(new_user)
        session.commit()
        session.refresh(new_user)
        return new_user

@app.get("/users")
def get_all_users():
    with Session(engine) as session:
        return session.exec(select(User)).all()

@app.get("/users/{user_id}")
def get_one_user(user_id: int):
    with Session(engine) as session:
        user = session.get(User, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user


@app.put("/users/{user_id}")
def update_user(user_id: int, data: UserCreate):
    with Session(engine) as session:
        user = session.get(User, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        user.name = data.name
        user.school = data.school
        session.commit()
        session.refresh(user)
        return user


@app.delete("/users/{user_id}")
def delete_user(user_id: int):
    with Session(engine) as session:
        user = session.get(User, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        session.delete(user)
        session.commit()
        return {"message": "User deleted"}

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
