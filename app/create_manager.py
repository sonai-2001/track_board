"""Create a Manager account from the trusted project terminal."""

import argparse
import asyncio
import sys
from getpass import getpass

from pydantic import ValidationError
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError

from app.database import AsyncSessionFactory
from app.models import User
from app.schemas.user import MAX_PASSWORD_LENGTH, NewAccountCredentials
from app.security import hash_password


async def create_manager(credentials: NewAccountCredentials) -> bool:
    """Insert a Manager and report whether the email was available."""
    statement = (
        insert(User)
        .values(
            email=str(credentials.email).lower(),
            password_hash=hash_password(credentials.password),
            role="manager",
        )
        .on_conflict_do_nothing(index_elements=[User.email])
        .returning(User.id)
    )
    async with AsyncSessionFactory.begin() as session:
        new_user_id = await session.scalar(statement)
    return new_user_id is not None


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a Track Board Manager account.")
    parser.add_argument("email", help="Email address for the new Manager")
    args = parser.parse_args()
    if not sys.stdin.isatty():
        parser.error("Run this command in an interactive terminal.")

    try:
        password = getpass("Password: ")
        confirmation = getpass("Confirm password: ")
    except (EOFError, KeyboardInterrupt):
        parser.exit(1, "\nManager creation cancelled.\n")

    if password != confirmation:
        parser.error("Passwords must match.")

    try:
        credentials = NewAccountCredentials(email=args.email, password=password)
    except ValidationError:
        parser.error(
            f"Enter a valid email and a password of 8 to {MAX_PASSWORD_LENGTH} characters."
        )

    try:
        created = asyncio.run(create_manager(credentials))
    except (OSError, SQLAlchemyError):
        print(
            "Could not save the Manager account. Check the database and migrations.",
            file=sys.stderr,
        )
        return 1

    if not created:
        print("An account with that email already exists.", file=sys.stderr)
        return 1

    print("Manager account created.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
