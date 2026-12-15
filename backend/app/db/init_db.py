"""
SentinelGuard – Database initialisation & demo seed data.
Run directly:  python -m backend.app.db.init_db
"""
from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from backend.app.core.security import hash_password
from backend.app.db.base import SessionLocal, engine
from backend.app.models import *  # noqa: F401, F403 – ensures all models are imported

log = logging.getLogger(__name__)

DEMO_USERS = [
    {
        "id": str(uuid.uuid4()),
        "email": "admin@sentinelguard.demo",
        "plain_password": "Admin@123!",
        "full_name": "Admin User",
        "role": "admin",
        "is_active": True,
    },
    {
        "id": str(uuid.uuid4()),
        "email": "analyst@sentinelguard.demo",
        "plain_password": "Analyst@123!",
        "full_name": "Fraud Analyst",
        "role": "analyst",
        "is_active": True,
    },
    {
        "id": str(uuid.uuid4()),
        "email": "viewer@sentinelguard.demo",
        "plain_password": "Viewer@123!",
        "full_name": "Dashboard Viewer",
        "role": "viewer",
        "is_active": True,
    },
]


def create_tables() -> None:
    from backend.app.db.base import Base  # noqa

    Base.metadata.create_all(bind=engine)
    log.info("All tables created (or already exist).")


def seed_users(db: Session) -> None:
    from backend.app.models.user import User

    for data in DEMO_USERS:
        existing = db.query(User).filter(User.email == data["email"]).first()
        if existing:
            log.debug("User %s already exists – skipping.", data["email"])
            continue
        user = User(
            id=data["id"],
            email=data["email"],
            hashed_password=hash_password(data["plain_password"]),
            full_name=data["full_name"],
            role=data["role"],
            is_active=data["is_active"],
            created_at=datetime.now(timezone.utc),
        )
        db.add(user)
        log.info("Seeded user: %s (%s)", data["email"], data["role"])
    db.commit()


def init_db() -> None:
    create_tables()
    with SessionLocal() as db:
        seed_users(db)
    log.info("Database initialisation complete.")


if __name__ == "__main__":
    import logging as _logging

    _logging.basicConfig(level=_logging.INFO)
    init_db()
