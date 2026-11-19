from fastapi import FastAPI 
from app.db import  Base,engine
from app.routers import user_type,user
from app.seed import create_user_types

from app.services.security import  make_hash,check_hash_value

Base.metadata.create_all(bind=engine)

create_user_types()


app = FastAPI(title="Jashaling API", version="0.0.1")
app.include_router(
    user_type.router,
    )

app.include_router(
        user.router
)





@app.get("/")
def root():
    return {"message": "Welcome to the Jashaling API!"}



   