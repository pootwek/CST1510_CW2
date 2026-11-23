"""Register users and check logins with bcrypt."""

from pathlib import Path

import bcrypt

USERS_FILE = Path(__file__).parent / "DATA" / "users.txt"


def generate_hash(password):
    """Make a bcrypt hash that can be saved as text."""
    password_bytes = password.encode("utf-8")
    password_hash = bcrypt.hashpw(password_bytes, bcrypt.gensalt())
    return password_hash.decode("utf-8")


def is_valid_hash(password, stored_hash):
    """Check a typed password against the saved bcrypt hash."""
    password_bytes = password.encode("utf-8")
    hash_bytes = stored_hash.encode("utf-8")
    return bcrypt.checkpw(password_bytes, hash_bytes)


def user_exists(username, path=USERS_FILE):
    """Return True if the username is already saved."""
    path = Path(path)
    if not path.exists():
        return False

    with open(path, "r", encoding="utf-8") as file:
        for line in file:
            stored_name, _ = line.strip().split(",", 1)
            if stored_name.lower() == username.strip().lower():
                return True
    return False


def register_user(username, password, path=USERS_FILE):
    """Save a new user and return a result with a message."""
    path = Path(path)
    username = username.strip()

    if username == "" or "," in username:
        return False, "Username cannot be empty or contain a comma."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    if user_exists(username, path):
        return False, "That username is already taken."

    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as file:
        file.write(f"{username},{generate_hash(password)}\n")
    return True, "Registered. You can log in now."


def login_user(username, password, path=USERS_FILE):
    """Check the login and return a result with a message."""
    path = Path(path)
    if path.exists():
        with open(path, "r", encoding="utf-8") as file:
            for line in file:
                stored_name, stored_hash = line.strip().split(",", 1)
                if stored_name.lower() == username.strip().lower():
                    if is_valid_hash(password, stored_hash):
                        return True, "Welcome back!"
                    break

    # Keep one message for both cases so the program does not reveal usernames.
    return False, "Wrong username or password."


def main():
    """Show a small menu for registering and logging in."""
    while True:
        print("\n1. Register\n2. Log in\n3. Exit")
        choice = input("> ")

        if choice == "3":
            print("Goodbye!")
            break
        elif choice in ("1", "2"):
            username = input("Username: ")
            password = input("Password: ")

            if choice == "1":
                ok, message = register_user(username, password)
            else:
                ok, message = login_user(username, password)

            print(("OK: " if ok else "NO: ") + message)
        else:
            print("Choose 1, 2 or 3.")


if __name__ == "__main__":
    main()