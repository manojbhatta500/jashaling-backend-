from fastapi import FastAPI 
from app.db import  Base,engine
from app.routers import user_type
from app.seed import create_user_types



Base.metadata.create_all(bind=engine)

create_user_types()


app = FastAPI(title="Jashaling API", version="0.0.1")
app.include_router(user_type.router)




@app.get("/")
def root():
    return {"message": "Welcome to the Jashaling API!"}



   