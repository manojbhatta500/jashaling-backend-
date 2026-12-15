from datetime import datetime, timedelta
from app.db import SessionLocal
from app.models import Invite
from tests.conftest import auth_header, get_role_id


def send_invite(client, token, email):
    response = client.post(
        "/invite/",
        json={"email": email, "user_type_id": get_role_id("Engineer")},
        headers=auth_header(token),
    )
    assert response.status_code == 200


def get_cart_rows_by_mail(client, token, email):
    response = client.get("/invite-cart/", headers=auth_header(token))
    assert response.status_code == 200
    return [row for row in response.json()["data"] if row["email"] == email]


def test_superadmin_sees_pending_invite(client, superadmin_token, sent_mails):
    send_invite(client, superadmin_token, "cart@test.com")

    response = client.get("/invite-cart/", headers=auth_header(superadmin_token))
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    with SessionLocal() as db:
        assert body["count"] == len(body["data"]) == db.query(Invite).count()

    row = get_cart_rows_by_mail(client, superadmin_token, "cart@test.com")[0]
    assert set(row.keys()) == {
        "id", "email", "user_type_id", "user_type", "invited_by_id", "invited_by_email",
        "is_used", "is_expired", "expires_at", "created_at",
    }
    assert row["user_type"] == "Engineer"
    assert row["invited_by_email"] == "boss@test.com"
    assert row["is_used"] is False
    assert row["is_expired"] is False


def test_accepted_invite_shows_used(client, superadmin_token, sent_mails):
    send_invite(client, superadmin_token, "cart_used@test.com")
    accept = client.post("/invite/accept", json={
        "email": "cart_used@test.com",
        "code": sent_mails["cart_used@test.com"],
        "password": "cartpass1",
    })
    assert accept.status_code == 200

    row = get_cart_rows_by_mail(client, superadmin_token, "cart_used@test.com")[0]
    assert row["is_used"] is True


def test_old_invite_shows_expired(client, superadmin_token, sent_mails):
    send_invite(client, superadmin_token, "cart_late@test.com")
    with SessionLocal() as db:
        invite_row = db.query(Invite).filter(Invite.email == "cart_late@test.com").first()
        invite_row.expires_at = datetime.utcnow() - timedelta(minutes=1)
        db.commit()

    row = get_cart_rows_by_mail(client, superadmin_token, "cart_late@test.com")[0]
    assert row["is_expired"] is True


def test_invite_cart_never_returns_code(client, superadmin_token, sent_mails):
    send_invite(client, superadmin_token, "cart_secret@test.com")
    response = client.get("/invite-cart/", headers=auth_header(superadmin_token))
    assert "code_hash" not in response.text
    assert "$2b$" not in response.text
    assert sent_mails["cart_secret@test.com"] not in response.text


def test_non_superadmin_cannot_see_invite_cart(client, engineer_token):
    response = client.get("/invite-cart/", headers=auth_header(engineer_token))
    assert response.status_code == 403


def test_invite_cart_needs_valid_token(client):
    assert client.get("/invite-cart/").status_code in (401, 403)
    assert client.get("/invite-cart/", headers=auth_header("fake-token")).status_code == 401
