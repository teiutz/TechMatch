"""Anonymous session management."""

from uuid import UUID

from sqlalchemy.orm import Session

from backend.app.models import UserSession

# ============================================================
# 1. Create Session
# ============================================================


def create_session(db: Session) -> UserSession:

    session = UserSession()

    db.add(session)
    db.commit()
    db.refresh(session)

    return session


# ============================================================
# 2. Retrieve Session
# ============================================================


def get_session(
    db: Session,
    session_id: UUID,
) -> UserSession | None:

    return db.get(UserSession, session_id)


# ============================================================
# 3. Delete Session
# ============================================================


def delete_session(
    db: Session,
    session: UserSession,
) -> None:

    db.delete(session)
    db.commit()
