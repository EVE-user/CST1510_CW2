"""
auth.py - Week 9: register and log in from the terminal.

Passwords are hashed with bcrypt. Users are kept in DATA/users.txt, one per line: username,hash

Run it:  python auth.py
"""
from pathlib import Path

import bcrypt
import pwinput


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


def register_user(username, password, hint="", path=USERS_FILE):
    """Add a new user. Returns (True or False, a message)."""
    username = username.strip()
    hint = hint.strip()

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


def get_password_hint(username, path=USERS_FILE):
    """Return the password hint for a given username, or None if not found."""
    if  path.exists():
        with open(path, "r") as f:
          for line in f:
            parts = line.strip().split(",", 2)

            if parts[0].lower() == username.lower():
                #Check if a hint exists and return it, otherwise return None
                 if len(parts) >= 3 and parts[2].strip():
                    return parts[2].strip()
                 else:
                    return None
    return None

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
                password = pwinput.pwinput(
                            prompt = "PASSWORD : ", mask = "*")

                checks = password_requirements(password)
                print("\nPassword requirements:")
                for requirement, met in checks.items():
                    status = "✓" if met else "✗"
                    print(f"{status} {requirement}")

                     
                if all(checks.values()):
                   break

                print("Password does not satisfy all requirements.")
                print("Please try again.\n")

            success, message = register_user(username,password)
            print(message)
        
        elif choice == "2":
            username = input("USERNAME: ")

            password = pwinput.pwinput(
                            prompt = "PASSWORD: ", mask = "*")
            
            success, message = login_user(username, password)
            print(message)

        else:
           print("Invalid choice. Please select 1, 2 or 3.")


if __name__ == "__main__":
    main()
