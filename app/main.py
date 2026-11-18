from fastapi import FastAPI 
from app.db import  Base,engine
from app.routers import user_type

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Jashaling API",
    description=(
        "Jashaling is a hardware-software Virtual Power Plant "
        "(VPP) platform designed to connect, monitor, and coordinate "
        "distributed energy resources."
    ),
    version="0.0.1",
)

app.include_router(user_type.router)

@app.get("/")
def root():
    return {"message": "Welcome to the Jashaling API!"}



   