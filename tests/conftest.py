# test setup : temp sqlite db + fake mailer, so tests never touch the real db or send mail
import os
import tempfile

TEST_DB_FOLDER = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(TEST_DB_FOLDER, "test.db")

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db import SessionLocal
from app.models import Users, UserType
from app.services import security
from app.services import mailer


@pytest.fixture
def sent_mails(monkeypatch):
    # every mail "sent" during a test lands here : {email: code}
    mails = {}

    def fake_send(to_email, invite_code):
        mails[to_email] = invite_code

    monkeypatch.setattr(mailer, "send_demo_email", fake_send)
    return mails


@pytest.fixture(scope="session")
def client():
    return TestClient(app)


def get_role_id(role_name):
    with SessionLocal() as db:
        return db.query(UserType).filter(UserType.name == role_name).first().id


def create_user_in_db(email, password, role_name):
    with SessionLocal() as db:
        new_user = Users(
            email=email,
            password_hash=security.make_hash(password),
            user_type_id=get_role_id(role_name),
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return new_user


def login_and_get_token(client, email, password):
    response = client.post("/user/login", json={"email": email, "password": password})
    return response.json()["access_token"]


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="session")
def superadmin_token(client):
    create_user_in_db("boss@test.com", "bosspass1", "Superadmin")
    return login_and_get_token(client, "boss@test.com", "bosspass1")


@pytest.fixture(scope="session")
def engineer_token(client):
    create_user_in_db("eng@test.com", "engpass12", "Engineer")
    return login_and_get_token(client, "eng@test.com", "engpass12")
