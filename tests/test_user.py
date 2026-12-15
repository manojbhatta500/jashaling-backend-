from app.db import SessionLocal
from app.services import user
from tests.conftest import create_user_in_db, auth_header


def test_login_success_and_me(client):
    create_user_in_db("login_ok@test.com", "goodpass1", "Operator")

    response = client.post("/user/login", json={"email": "login_ok@test.com", "password": "goodpass1"})
    assert response.status_code == 200
    token = response.json()["access_token"]

    me = client.get("/user/me", headers=auth_header(token))
    assert me.status_code == 200
    assert me.json()["user"]["email"] == "login_ok@test.com"
    assert me.json()["user"]["user_type"] == "Operator"


def test_login_wrong_password(client):
    create_user_in_db("login_bad@test.com", "goodpass1", "Operator")
    response = client.post("/user/login", json={"email": "login_bad@test.com", "password": "wrongpass1"})
    assert response.status_code == 400
    assert response.json()["detail"] == "invalid password. please try again"


def test_login_unknown_user(client):
    response = client.post("/user/login", json={"email": "nobody@test.com", "password": "whatever1"})
    assert response.status_code == 400
    assert "does not exist" in response.json()["detail"]


def test_login_short_password(client):
    response = client.post("/user/login", json={"email": "x@test.com", "password": "short"})
    assert response.status_code == 400


def test_me_bad_token(client):
    response = client.get("/user/me", headers=auth_header("not-a-real-token"))
    assert response.status_code == 401


def test_me_no_token(client):
    response = client.get("/user/me")
    assert response.status_code in (401, 403)


def test_public_signup_is_gone(client):
    # accounts are only created by invite, nobody can make themselves a Superadmin
    payload = {"email": "hacker@test.com", "password": "signpass1", "user_type": 1}
    assert client.post("/user/signup", json=payload).status_code == 404

    with SessionLocal() as db:
        assert user.does_user_exists_by_mail(db, "hacker@test.com") is None


def login(client, email, password):
    return client.post("/user/login", json={"email": email, "password": password})


def test_login_ignores_capital_letters_in_email(client):
    create_user_in_db("Cap.User@test.com", "goodpass1", "Operator")

    for typed_email in ["Cap.User@test.com", "cap.user@test.com", "CAP.USER@TEST.COM"]:
        response = login(client, typed_email, "goodpass1")
        assert response.status_code == 200
        assert response.json()["user"]["email"] == "Cap.User@test.com"


def test_login_password_capital_letters_still_matter(client):
    create_user_in_db("cappass@test.com", "goodpass1", "Operator")
    assert login(client, "CapPass@test.com", "GOODPASS1").status_code == 400


def test_old_accounts_with_same_mail_in_other_letters_stay_separate(client):
    first = create_user_in_db("Twin@test.com", "firstpass1", "Operator")
    second = create_user_in_db("twin@test.com", "secondpass1", "Engineer")

    assert login(client, "Twin@test.com", "firstpass1").json()["user"]["id"] == first.id
    assert login(client, "twin@test.com", "secondpass1").json()["user"]["id"] == second.id
    assert login(client, "twin@test.com", "firstpass1").status_code == 400
