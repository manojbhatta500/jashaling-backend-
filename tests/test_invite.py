from datetime import datetime, timedelta
from app.db import SessionLocal
from app.models import Invite
from app.services import mailer
from tests.conftest import get_role_id, auth_header, create_user_in_db


def send_invite(client, token, email, role_name="Engineer"):
    return client.post(
        "/invite/",
        json={"email": email, "user_type_id": get_role_id(role_name)},
        headers=auth_header(token),
    )


def test_full_invite_flow(client, superadmin_token, sent_mails):
    response = send_invite(client, superadmin_token, "new@test.com")
    assert response.status_code == 200
    code = sent_mails["new@test.com"]

    verify = client.post("/invite/verify", json={"email": "new@test.com", "code": code})
    assert verify.status_code == 200
    assert verify.json()["user_type"] == "Engineer"

    accept = client.post("/invite/accept", json={"email": "new@test.com", "code": code, "password": "newpass123"})
    assert accept.status_code == 200

    login = client.post("/user/login", json={"email": "new@test.com", "password": "newpass123"})
    assert login.status_code == 200
    me = client.get("/user/me", headers=auth_header(login.json()["access_token"]))
    assert me.json()["user"]["user_type"] == "Engineer"

    # code is one time only
    again = client.post("/invite/accept", json={"email": "new@test.com", "code": code, "password": "newpass123"})
    assert again.status_code == 400


def test_only_superadmin_can_invite(client, engineer_token, sent_mails):
    response = send_invite(client, engineer_token, "x1@test.com")
    assert response.status_code == 403


def test_invite_needs_token(client):
    response = client.post("/invite/", json={"email": "x2@test.com", "user_type_id": 1})
    assert response.status_code in (401, 403)


def test_invite_unknown_role(client, superadmin_token, sent_mails):
    response = client.post(
        "/invite/",
        json={"email": "x3@test.com", "user_type_id": 999},
        headers=auth_header(superadmin_token),
    )
    assert response.status_code == 400


def test_invite_existing_user(client, superadmin_token, sent_mails):
    create_user_in_db("already@test.com", "somepass1", "Admin")
    response = send_invite(client, superadmin_token, "already@test.com")
    assert response.status_code == 400


def test_wrong_code(client, superadmin_token, sent_mails):
    send_invite(client, superadmin_token, "wrong@test.com")
    verify = client.post("/invite/verify", json={"email": "wrong@test.com", "code": "nope"})
    assert verify.status_code == 400
    assert verify.json()["detail"] == "invalid invite code"


def get_invite_rows(email):
    with SessionLocal() as db:
        return db.query(Invite).filter(Invite.email == email).all()


def make_invite_expired(email):
    with SessionLocal() as db:
        invite_row = db.query(Invite).filter(Invite.email == email).first()
        invite_row.expires_at = datetime.utcnow() - timedelta(minutes=1)
        db.commit()


def test_cannot_invite_same_mail_twice(client, superadmin_token, sent_mails):
    send_invite(client, superadmin_token, "twice@test.com")
    first_code = sent_mails.pop("twice@test.com")

    second = send_invite(client, superadmin_token, "twice@test.com")
    assert second.status_code == 400
    assert second.json()["detail"] == "this email already has a pending invite"

    # no second mail, no second row, and the first code still works
    assert "twice@test.com" not in sent_mails
    assert len(get_invite_rows("twice@test.com")) == 1
    verify = client.post("/invite/verify", json={"email": "twice@test.com", "code": first_code})
    assert verify.status_code == 200


def test_expired_invite_reuses_same_row(client, superadmin_token, sent_mails):
    send_invite(client, superadmin_token, "again@test.com")
    old_code = sent_mails["again@test.com"]
    old_id = get_invite_rows("again@test.com")[0].id
    make_invite_expired("again@test.com")

    response = send_invite(client, superadmin_token, "again@test.com", "Operator")
    assert response.status_code == 200
    new_code = sent_mails["again@test.com"]

    rows = get_invite_rows("again@test.com")
    assert len(rows) == 1
    assert rows[0].id == old_id

    old_verify = client.post("/invite/verify", json={"email": "again@test.com", "code": old_code})
    assert old_verify.status_code == 400
    new_verify = client.post("/invite/verify", json={"email": "again@test.com", "code": new_code})
    assert new_verify.status_code == 200
    assert new_verify.json()["user_type"] == "Operator"


def test_mail_failure_keeps_old_expired_row(client, superadmin_token, sent_mails, monkeypatch):
    send_invite(client, superadmin_token, "keep@test.com")
    make_invite_expired("keep@test.com")
    old_hash = get_invite_rows("keep@test.com")[0].code_hash

    def broken_mail(to_email, invite_code):
        raise RuntimeError("smtp down")

    monkeypatch.setattr(mailer, "send_demo_email", broken_mail)
    assert send_invite(client, superadmin_token, "keep@test.com").status_code == 400

    rows = get_invite_rows("keep@test.com")
    assert len(rows) == 1
    assert rows[0].code_hash == old_hash


def test_expired_code(client, superadmin_token, sent_mails):
    send_invite(client, superadmin_token, "late@test.com")
    with SessionLocal() as db:
        invite_row = db.query(Invite).filter(Invite.email == "late@test.com").first()
        invite_row.expires_at = datetime.utcnow() - timedelta(minutes=1)
        db.commit()

    verify = client.post("/invite/verify", json={"email": "late@test.com", "code": sent_mails["late@test.com"]})
    assert verify.status_code == 400
    assert "expired" in verify.json()["detail"]


def test_accept_short_password(client, superadmin_token, sent_mails):
    send_invite(client, superadmin_token, "shortpw@test.com")
    code = sent_mails["shortpw@test.com"]
    accept = client.post("/invite/accept", json={"email": "shortpw@test.com", "code": code, "password": "short"})
    assert accept.status_code == 400


def test_mail_failure_saves_nothing(client, superadmin_token, monkeypatch):
    def broken_mail(to_email, invite_code):
        raise RuntimeError("smtp down")

    monkeypatch.setattr(mailer, "send_demo_email", broken_mail)
    response = send_invite(client, superadmin_token, "fail@test.com")
    assert response.status_code == 400

    with SessionLocal() as db:
        assert db.query(Invite).filter(Invite.email == "fail@test.com").count() == 0


def accept_invite(client, email, code, password):
    return client.post("/invite/accept", json={"email": email, "code": code, "password": password})


def test_code_with_spaces_around_it_works(client, superadmin_token, sent_mails):
    send_invite(client, superadmin_token, "spaces@test.com")
    code = " " + sent_mails["spaces@test.com"] + "\n"
    verify = client.post("/invite/verify", json={"email": "spaces@test.com", "code": code})
    assert verify.status_code == 200
    assert accept_invite(client, "spaces@test.com", code, "goodpass1").status_code == 200


def test_email_capital_letters_do_not_matter(client, superadmin_token, sent_mails):
    send_invite(client, superadmin_token, "Big.Name@test.com")
    code = sent_mails["Big.Name@test.com"]

    verify = client.post("/invite/verify", json={"email": "big.name@test.com", "code": code})
    assert verify.status_code == 200
    assert verify.json()["email"] == "Big.Name@test.com"

    # same mail in other letters is still one invite
    assert send_invite(client, superadmin_token, "BIG.name@test.com").status_code == 400

    accept = accept_invite(client, "big.name@test.com", code, "goodpass1")
    assert accept.status_code == 200
    login_mail = accept.json()["user"]["email"]
    login = client.post("/user/login", json={"email": login_mail, "password": "goodpass1"})
    assert login.status_code == 200


def test_code_capital_letters_do_matter(client, superadmin_token, sent_mails, monkeypatch):
    monkeypatch.setattr("app.services.security.generate_password", lambda length: "aBcDeF12")
    send_invite(client, superadmin_token, "codecase@test.com")
    verify = client.post("/invite/verify", json={"email": "codecase@test.com", "code": "AbCdEf12"})
    assert verify.status_code == 400


def test_accept_bad_passwords(client, superadmin_token, sent_mails):
    send_invite(client, superadmin_token, "badpw@test.com")
    code = sent_mails["badpw@test.com"]

    only_spaces = accept_invite(client, "badpw@test.com", code, " " * 8)
    assert only_spaces.status_code == 400
    assert only_spaces.json()["detail"] == "password cannot be only spaces"

    too_long = accept_invite(client, "badpw@test.com", code, "x" * 73)
    assert too_long.status_code == 400
    assert "too long" in too_long.json()["detail"]

    # a rejected password does not use up the code
    assert accept_invite(client, "badpw@test.com", code, "x" * 72).status_code == 200


def test_double_click_accept_gives_clean_error(client, superadmin_token, sent_mails, monkeypatch):
    send_invite(client, superadmin_token, "double@test.com")
    code = sent_mails["double@test.com"]
    create_user_in_db("double@test.com", "firstpass1", "Engineer")

    # act like the other request saved the user just after our "already exists" check
    monkeypatch.setattr("app.services.user.does_user_exists_by_mail", lambda db, email: None)
    response = accept_invite(client, "double@test.com", code, "secondpass1")
    assert response.status_code == 400
    assert response.json()["detail"] == "A user with this email already exists"


def test_cannot_invite_existing_user_in_other_letters(client, superadmin_token, sent_mails):
    create_user_in_db("Member@test.com", "goodpass1", "Engineer")
    response = send_invite(client, superadmin_token, "member@test.com")
    assert response.status_code == 400
    assert response.json()["detail"] == "A user with this email already exists"
