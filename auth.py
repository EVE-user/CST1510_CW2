"""
auth.py - Week 9: register and log in from the terminal.

Passwords are hashed with bcrypt. Users are kept in DATA/users.txt, one per line: username,hash

Run it:  python auth.py
"""

import random
from pathlib import Path

import bcrypt
import questionary


USERS_FILE = Path(__file__).parent / "DATA" / "users.txt"


def generate_hash(password):
    """Turn a password into a bcrypt hash (returned as text)."""
    byte_password = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(byte_password, salt)
    return hashed.decode("utf-8")


def is_valid_hash(password, hashed):
    """True if the password matches the stored hash."""
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


def user_exists(username, path=USERS_FILE):
    """True if this username is already in the file."""
    if not path.exists():
        return False
    with open(path, "r") as file:
        for line in file:
            stored_name, _ = line.strip().split(",", 1)
            if stored_name.lower() == username.lower():
                return True
    return False


def register_user(username, password, path=USERS_FILE):
    """Add a new user. Returns (True or False, a message)."""
    username = username.strip()
    if username == "" or "," in username:
        return False, "Username cannot be empty or contain a comma."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."
    
    if user_exists(username, path):
        return False, "The username you input is already taken."

    path.parent.mkdir(exist_ok=True)
    with open(path, "a") as file:
        file.write(f"{username},{generate_hash(password)}\n")
    return True,"Successfully registered (•‿•)"


def login_user(username, password, path=USERS_FILE):
    """Check a username and password. Returns (True or False, a message)."""
    if path.exists():
        with open(path, "r") as file:
            for line in file:
                stored_name, stored_hash = line.strip().split(",", 1)
                if stored_name.lower() == username.strip().lower():
                    if is_valid_hash(password, stored_hash):
                        return True, "Welcome back!"
                    break
    return False, "Incorrect username or password (■_■)"      # the same message for both problems, on purpose



BLUSH = "\033[38;5;225m"      # Very soft cool pink (for options)
ROSE = "\033[38;5;219m"       # Soft pastel magenta-pink (for title)
LILAC = "\033[38;5;147m"      # Cool pastel periwinkle-lavender (for borders)
DIM_LILAC = "\033[38;5;189m"  # Muted pale lilac (for bottom divider & Terminate)
RESET = "\033[0m"


def show_menu():
    """Print a sleek pink and lavender carded menu"""
    print(f"\n{LILAC}====================================================={RESET}")
    print(f"{ROSE}                     ACCOUNT PORTAL")
    print(f"{LILAC}====================================================={RESET}")
    print(f"{BLUSH}                       1.REGISTER {RESET}")
    print(f"{BLUSH}                       2.LOG IN{RESET}")
    print(f"{BLUSH}                       3.TERMINATE {RESET}")
    print(f"{LILAC}-----------------------------------------------------{RESET}")

def main():
    """A small menu to try it out."""
    while True:
        show_menu()
        choice = input ("> ")

        if choice == "3":
            print("AU REVOIR (•̀ᴗ•́)و")
            break

        if choice in ("1", "2"):
            name = questionary.text("USERNAME : ").ask()
            password = questionary.password("PASSWORD : ").ask()

            if choice == "1":
                ok, message = register_user(name, password)

            else:
                ok, message = login_user(name, password)
            print(("" if ok else "") + message)


if __name__ == "__main__":
    main()
