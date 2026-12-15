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


def test_signup_and_duplicate(client):
    payload = {"email": "signup@test.com", "password": "signpass1", "user_type": 1}
    first = client.post("/user/signup", json=payload)
    assert first.json()["status"] == "success"

    second = client.post("/user/signup", json=payload)
    assert second.json()["status"] == "failed"
