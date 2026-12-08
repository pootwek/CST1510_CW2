"""Tests for record handling and user accounts."""

import sqlite3

import pytest

from app_model.records import (
    EarthquakeRecord,
    add_record,
    delete_record,
    search_records,
    update_record,
)
from app_model.schema import create_user_table
from app_model.users import (
    generate_hash,
    get_user,
    get_all_users,
    is_valid_hash,
    login_user,
    register_user,
)


@pytest.fixture
def connection(tmp_path):
    """Make a fresh temporary database for each test."""
    database_path = tmp_path / "test.db"
    conn = sqlite3.connect(database_path)
    create_user_table(conn)
    conn.execute("""
        CREATE TABLE records (
            time TEXT,
            place TEXT,
            mag REAL,
            mag_type TEXT,
            depth_km REAL,
            significance INTEGER,
            tsunami INTEGER
        )
    """)
    conn.commit()
    yield conn
    conn.close()


def sample_values(place="Near the coast"):
    """Return one set of earthquake values for database tests."""
    return {
        "time": "2026-01-01 12:00:00",
        "place": place,
        "mag": 3.2,
        "mag_type": "ml",
        "depth_km": 8.5,
        "significance": 120,
        "tsunami": 0,
    }


def test_earthquake_record_stores_form_values():
    """The object should keep the values it was created with."""
    values = sample_values()

    record = EarthquakeRecord(values)

    assert record.values == values


def test_to_dict_returns_a_separate_copy():
    """Changing the returned dictionary should not change the object."""
    record = EarthquakeRecord(sample_values())

    values = record.to_dict()
    values["place"] = "Changed outside the object"

    assert record.values["place"] == "Near the coast"


def test_add_record_saves_values_to_database(connection):
    """Adding a record should insert its values into SQLite."""
    add_record(connection, EarthquakeRecord(sample_values()))

    row = connection.execute("SELECT place, mag FROM records").fetchone()

    assert row == ("Near the coast", 3.2)


def test_search_records_finds_partial_place(connection):
    """Searching should find a record when part of its place matches."""
    add_record(connection, EarthquakeRecord(sample_values("Near the coast")))

    results = search_records(connection, "place", "coast")

    assert len(results) == 1
    assert results.iloc[0]["place"] == "Near the coast"


def test_update_record_changes_the_selected_value(connection):
    """Updating a row ID should change that row's selected column."""
    add_record(connection, EarthquakeRecord(sample_values()))

    changed_rows = update_record(connection, 1, "mag", 4.1)
    magnitude = connection.execute(
        "SELECT mag FROM records WHERE rowid = ?", (1,)
    ).fetchone()[0]

    assert changed_rows == 1
    assert magnitude == 4.1


def test_delete_record_removes_only_the_selected_row(connection):
    """Deleting one row should leave other rows in the table."""
    add_record(connection, EarthquakeRecord(sample_values("First place")))
    add_record(connection, EarthquakeRecord(sample_values("Second place")))

    deleted_rows = delete_record(connection, 1)
    remaining = connection.execute("SELECT place FROM records").fetchall()

    assert deleted_rows == 1
    assert remaining == [("Second place",)]


def test_password_hash_is_not_plain_text_and_checks_correctly():
    """A bcrypt hash should differ from the password and verify it safely."""
    password = "safe-password-123"
    password_hash = generate_hash(password)

    assert password_hash != password
    assert is_valid_hash(password, password_hash)
    assert not is_valid_hash("wrong-password", password_hash)


def test_registration_rejects_a_short_password(connection):
    """A password shorter than eight characters should not create an account."""
    success, message = register_user(connection, "learner", "short")

    assert not success
    assert "8 characters" in message
    assert get_all_users(connection) == []


def test_registration_trims_username_and_saves_hashed_password(connection):
    """Registration should trim the username and save the password hash."""
    success, _ = register_user(connection, "  learner  ", "safe-password-123")
    user = get_user(connection, "learner")

    assert success
    assert user[1] == "learner"
    assert user[2] != "safe-password-123"
    assert user[3] == "user"


def test_registration_rejects_duplicate_username(connection):
    """Usernames are case-insensitive and cannot be registered twice."""
    first_success, _ = register_user(connection, "learner", "safe-password-123")
    second_success, message = register_user(
        connection, "LEARNER", "another-password-456"
    )

    assert first_success
    assert not second_success
    assert "already taken" in message
    assert len(get_all_users(connection)) == 1


def test_login_accepts_the_correct_password(connection):
    """A registered user should be able to log in with the right password."""
    register_user(connection, "learner", "safe-password-123")

    success, message = login_user(connection, "learner", "safe-password-123")

    assert success
    assert message == "Welcome back!"


def test_login_rejects_the_wrong_password(connection):
    """A registered user should not log in with a wrong password."""
    register_user(connection, "learner", "safe-password-123")

    success, message = login_user(connection, "learner", "wrong-password")

    assert not success
    assert message == "Wrong username or password."
