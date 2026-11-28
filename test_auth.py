from pathlib import Path

import auth


def setup_database(tmp_path, monkeypatch):
    monkeypatch.setattr(auth, "DB_PATH", tmp_path / "test_users.db")
    auth.init_db()


def test_create_and_authenticate_by_email(tmp_path, monkeypatch):
    setup_database(tmp_path, monkeypatch)
    success, message = auth.create_user("Test User", "Test@Example.com", "", "securepass123")
    assert success, message

    success, user = auth.authenticate("test@example.com", "securepass123")
    assert success
    assert user["name"] == "Test User"


def test_create_and_authenticate_by_mobile(tmp_path, monkeypatch):
    setup_database(tmp_path, monkeypatch)
    success, message = auth.create_user("Mobile User", "", "+91 98765 43210", "securepass123")
    assert success, message

    success, user = auth.authenticate("919876543210", "securepass123")
    assert success
    assert user["mobile"] == "919876543210"


def test_duplicate_email_is_rejected(tmp_path, monkeypatch):
    setup_database(tmp_path, monkeypatch)
    assert auth.create_user("First", "same@example.com", "", "securepass123")[0]
    success, message = auth.create_user("Second", "same@example.com", "", "securepass123")
    assert not success
    assert "already exists" in message


def test_wrong_password_is_rejected(tmp_path, monkeypatch):
    setup_database(tmp_path, monkeypatch)
    auth.create_user("Test", "test@example.com", "", "securepass123")
    assert auth.authenticate("test@example.com", "wrongpassword")[0] is False
