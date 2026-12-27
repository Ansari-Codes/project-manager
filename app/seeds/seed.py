import asyncio
import argparse
from datetime import datetime, timezone
import os

from bcrypt import gensalt, hashpw
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.Core.database import async_session
from app.Core.constants import ADMIN_ROLE_DESCRIPTION, ADMIN_ROLE_NAME

import app.Models  # noqa: F401

from app.Models import Permission, Role, RolePermissions
from app.Models.UserModel import User, UserStatus

# -----------------------------------------------
# Seed definitions
# -----------------------------------------------

PERMISSIONS = [
    {
        "name": "user.create",
        "description": "Create users",
    },
    {
        "name": "user.approve",
        "description": "Approve user accounts",
    },
    {
        "name": "user.suspend",
        "description": "Suspend user accounts",
    },
    {
        "name": "role.create",
        "description": "Create roles",
    },
    {
        "name": "role.assign",
        "description": "Assigns roles",
    },
    {
        "name": "role.delete",
        "description": "Delete roles",
    },
]

ROLES = [
    {
        "name": "user",
        "description": "Default user role",
    },
    {
        "name": ADMIN_ROLE_NAME,
        "description": ADMIN_ROLE_DESCRIPTION,
    },
]

ROLE_PERMISSIONS = {
    "user": [],
    ADMIN_ROLE_NAME: [n["name"] for n in PERMISSIONS],
}


# -----------------------------------------------
# Seed permissions
# -----------------------------------------------


async def seed_permissions(session: AsyncSession) -> None:
    result = await session.execute(select(Permission))
    existing = {permission.name: permission for permission in result.scalars().all()}

    for data in PERMISSIONS:
        if data["name"] not in existing:
            session.add(Permission(**data))

    await session.flush()


# -----------------------------------------------
# Seed roles
# -----------------------------------------------


async def seed_roles(session: AsyncSession) -> None:
    result = await session.execute(select(Role))
    existing = {role.name: role for role in result.scalars().all()}

    for data in ROLES:
        if data["name"] not in existing:
            session.add(Role(**data))

    await session.flush()


# -----------------------------------------------
# Seed role-permission associations
# -----------------------------------------------


async def seed_role_permissions(session: AsyncSession) -> None:
    roles_result = await session.execute(select(Role))
    roles = {role.name: role for role in roles_result.scalars().all()}

    permissions_result = await session.execute(select(Permission))
    permissions = {
        permission.name: permission for permission in permissions_result.scalars().all()
    }

    links_result = await session.execute(select(RolePermissions))
    existing_links = {
        (link.role_id, link.perm_id) for link in links_result.scalars().all()
    }

    for role_name, permission_names in ROLE_PERMISSIONS.items():
        role = roles.get(role_name)

        if role is None:
            raise ValueError(f"Role '{role_name}' does not exist")

        for permission_name in permission_names:
            permission = permissions.get(permission_name)

            if permission is None:
                raise ValueError(f"Permission '{permission_name}' does not exist")

            pair = (role.id, permission.id)

            if pair not in existing_links:
                session.add(
                    RolePermissions(
                        role_id=role.id,
                        perm_id=permission.id,
                    )
                )
                existing_links.add(pair)

    await session.flush()

# -----------------------------------------------
# Seed super-admin
# -----------------------------------------------


def bootstrap_admin_credentials() -> tuple[str, str]:
    username = os.environ.get("SEED_ADMIN_USERNAME")
    password = os.environ.get("SEED_ADMIN_PASSWORD")

    if not username or not password:
        raise RuntimeError(
            "No super admin exists. Set SEED_ADMIN_USERNAME and "
            "SEED_ADMIN_PASSWORD in the process environment to bootstrap one."
        )
    if username != username.strip() or len(username) > 50:
        raise ValueError("SEED_ADMIN_USERNAME must be 1-50 characters without padding.")
    if len(password) < 16 or len(password.encode("utf-8")) > 72:
        raise ValueError(
            "SEED_ADMIN_PASSWORD must be at least 16 characters and at most "
            "72 UTF-8 bytes."
        )

    return username, password


async def seed_admin(session: AsyncSession) -> None:
    admin_role = (await session.execute(select(Role).where(
        Role.name == ADMIN_ROLE_NAME
    ))).scalar_one_or_none()

    if admin_role is None:
        raise ValueError(f"Role '{ADMIN_ROLE_NAME}' does not exist")

    existing_admin = (
        await session.execute(
            select(User).where(User.role_id == admin_role.id).limit(1)
        )
    ).scalar_one_or_none()

    if existing_admin is not None:
        return

    username, password = bootstrap_admin_credentials()
    username_exists = (
        await session.execute(select(User).where(User.username == username))
    ).scalar_one_or_none()
    if username_exists is not None:
        raise ValueError(
            "SEED_ADMIN_USERNAME already belongs to a non-super-admin account."
        )

    session.add(
        User(
            username=username,
            password_hash=hashpw(password.encode("utf-8"), gensalt()).decode(),
            role_id=admin_role.id,
            is_approved=True,
            approved_at=datetime.now(timezone.utc),
            status=UserStatus.ACTIVE,
        )
    )

    await session.flush()


# -----------------------------------------------
# Main seed operation
# -----------------------------------------------


async def seed_database(session: AsyncSession) -> None:
    try:
        await seed_permissions(session)
        await seed_roles(session)
        await seed_role_permissions(session)
        await seed_admin(session)

        await session.commit()

        print("Database seeded successfully!")

    except Exception:
        await session.rollback()
        raise


async def main(argv: list[str] | None = None) -> None:
    argparse.ArgumentParser(
        description="Seed reference data and securely bootstrap the first super admin."
    ).parse_args(argv)

    async with async_session() as session:
        await seed_database(session)


if __name__ == "__main__":
    import sys

    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    asyncio.run(main())
