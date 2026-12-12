"""Anonymous user session database model."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database import Base


class UserSession(Base):
    __tablename__ = "sessions"

    # --------------------------------------------------------
    # 1. Session Identity
    # --------------------------------------------------------

    session_id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4,
    )

    # --------------------------------------------------------
    # 2. Questionnaire Preferences
    # --------------------------------------------------------

    preferences: Mapped[dict] = mapped_column(
        JSONB,
        default=dict,
    )

    # --------------------------------------------------------
    # 3. Timestamps
    # --------------------------------------------------------

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
