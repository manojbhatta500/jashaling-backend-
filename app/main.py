from fastapi import FastAPI 
from app.db import  Base,engine
from app.routers import user_type,user,invite
from app.all_users.routers import all_users_router
from app.invite_cart.routers import invite_cart_router
from app.seed import create_user_types
from fastapi.middleware.cors import CORSMiddleware


from app.services.security import  make_hash,check_hash_value

from app.services import mailer

Base.metadata.create_all(bind=engine)

create_user_types()




app = FastAPI(title="Jashaling API", version="0.0.1")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # fine for local dev
    allow_methods=["*"],
    allow_headers=["*"],
)




app.include_router(
    user_type.router,
    )

app.include_router(
        user.router
)

app.include_router(
        invite.router
)

app.include_router(
        all_users_router.router
)

app.include_router(
        invite_cart_router.router
)


#mailer.send_demo_email("manoj.bhatta@yorksj.ac.uk","xyz")








@app.get("/")
def root():
    return {"message": "Welcome to the Jashaling API!"}



   