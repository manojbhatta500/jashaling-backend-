from tests.conftest import auth_header, create_user_in_db


def test_superadmin_gets_all_users(client, superadmin_token):
    create_user_in_db("listed@test.com", "listpass1", "Consumer")

    response = client.get("/all-users/", headers=auth_header(superadmin_token))
    assert response.status_code == 200

    body = response.json()
    assert body["status"] == "success"
    assert body["count"] == len(body["data"])

    emails = [row["email"] for row in body["data"]]
    assert "listed@test.com" in emails
    assert "boss@test.com" in emails

    listed = [row for row in body["data"] if row["email"] == "listed@test.com"][0]
    assert listed["user_type"] == "Consumer"
    assert set(listed.keys()) == {"id", "email", "user_type_id", "user_type", "created_at"}


def test_all_users_never_returns_password(client, superadmin_token):
    response = client.get("/all-users/", headers=auth_header(superadmin_token))
    assert "password" not in response.text
    assert "hash" not in response.text


def test_non_superadmin_cannot_list(client, engineer_token):
    response = client.get("/all-users/", headers=auth_header(engineer_token))
    assert response.status_code == 403


def test_list_needs_token(client):
    response = client.get("/all-users/")
    assert response.status_code in (401, 403)
