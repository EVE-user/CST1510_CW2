"""
auth.py - Week 9: register and log in from the terminal.

Passwords are hashed with bcrypt. Users are kept in DATA/users.txt, one per line: username,hash

Run it:  python auth.py
"""

import random
from pathlib import Path

import bcrypt
import pwinput

import readchar
import sys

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

def password_requirements(password):
    return {
       "At least 8 characters": len(password) >= 8,
        "One uppercase letter": any(char.isupper() for char in password),
        "One lowercase letter": any(char.islower() for char in password),
        "At least one number": any(char.isdigit() for char in password),
        "One special character": any(char in "!@#$%^&*" for char in password)

    }

def live_password_input():

    password = ""

    def display_requirements():
        checks = password_requirements(password)

        sys.stdout.write("\r\033[2K")
        sys.stdout.write("PASSWORD: " + "*" * len(password))

        sys.stdout.write("\033[s\033[J")
        sys.stdout.write("\nPassword requirements:\n")

        for requirement, passed in checks.items():

            symbol = "✓" if passed else "✗"
            sys.stdout.write(f"{symbol} {requirement}\n")

        sys.stdout.write("\033[u")
        sys.stdout.flush()

    display_requirements()

    while True:

        key = readchar.readkey()

        if key in (readchar.key.ENTER, "\r", "\n"):

            sys.stdout.write("\033[s\033[J\r\n")
            sys.stdout.flush()

            return password

        elif key in (readchar.key.BACKSPACE, "\x7f", "\b"):

            password = password[:-1]

        elif key == "\x03":

            raise KeyboardInterrupt

        elif len(key) == 1 and key.isprintable():

            password += key

        display_requirements()


def register_user(username, password, path=USERS_FILE):
    """Add a new user. Returns (True or False, a message)."""
    username = username.strip()

    if username == "" or "," in username:
        return False, "Username cannot be empty or contain a comma."

    if not all (password_requirements(password).values()):
        return False, "Password does not satisfy the necessary requirements."
    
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



def show_menu():
    """Print a carded menu"""
    print(f"=======================================================")
    print(f"                      * ACCOUNT PORTAL *")
    print(f"=======================================================")
    print(f"                       [1] REGISTER")
    print(f"                       [2] LOG IN")
    print(f"                       [3] TERMINATE ")
    print(f"-------------------------------------------------------")
    print(f"             Please select an option to continue.")
    print(f"-------------------------------------------------------")

def main():
    """A small menu to try it out."""

    while True:
        show_menu()
        choice = input("  ➜ ")

        if choice == "3":
            print("AU REVOIR (•̀ᴗ•́)و")
            break

        elif choice == "1":
            username = input("USERNAME : ")

            while True:
                password = live_password_input()
                     
                if all(password_requirements(password).values()):
                   break

                print("Password does not satisfy all requirements.")
                print("Please try again.\n")

            _, message = register_user(username,password)
            print(message)
        
        elif choice == "2":
            username = input("USERNAME: ")

            password = pwinput.pwinput(
                            prompt = "PASSWORD: ", mask = "*")
            
            _, message = register_user(username, password)

        else:
           print("Invalid choice. Please select 1, 2 or 3.")


if __name__ == "__main__":
    main()
