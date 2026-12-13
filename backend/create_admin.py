from getpass import getpass

from argon2 import PasswordHasher
from argon2.exceptions import HashingError
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from database.connection import SessionLocal
from database.models import Admin

password_hasher = PasswordHasher()


def create_first_admin():
    print("\n========== FITFLOW FIRST ADMIN SETUP ==========\n")

    username = input("Admin username: ").strip()
    email = input("Admin email: ").strip().lower()

    if not username or len(username) > 50:
        print("Invalid username. Use 1-50 characters.")
        return

    if not email or len(email) > 255 or "@" not in email:
        print("Please enter a valid email.")
        return

    password = getpass("Create admin password: ")
    confirm_password = getpass("Confirm admin password: ")

    if password != confirm_password:
        print("Passwords do not match.")
        return

    if len(password) < 12:
        print("Password must contain at least 12 characters.")
        return

    if len(password) > 128:
        print("Password is too long.")
        return

    try:
        with SessionLocal() as session:
            with session.begin():
                admin_count = session.scalar(select(func.count()).select_from(Admin))

                if admin_count:
                    print("An admin already exists. " "First-admin setup is disabled.")
                    return

                admin = Admin(
                    username=username,
                    email=email,
                    password_hash=password_hasher.hash(password),
                    is_active=True,
                )

                session.add(admin)
                session.flush()

                admin_id = admin.id

        print("\nFirst admin created successfully!")
        print(f"Admin ID: {admin_id}")
        print(f"Username: {username}")
        print("Password stored as an Argon2id hash.")

    except IntegrityError:
        print("Account creation failed due to a duplicate record.")
    except HashingError:
        print("Password hashing failed.")
    except Exception:
        print("Admin setup failed. Check your database connection.")


if __name__ == "__main__":
    create_first_admin()
