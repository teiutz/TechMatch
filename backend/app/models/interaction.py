"""Product interaction database model."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database import Base


class Interaction(Base):
    __tablename__ = "interactions"

    __table_args__ = (
        CheckConstraint(
            "interaction_type IN ('like', 'dislike')",
            name="ck_interaction_type",
        ),
    )

    # --------------------------------------------------------
    # 1. Session and Product References
    # --------------------------------------------------------

    session_id: Mapped[UUID] = mapped_column(
        ForeignKey(
            "sessions.session_id",
            ondelete="CASCADE",
        ),
        primary_key=True,
    )

    product_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "products.product_id",
            ondelete="CASCADE",
        ),
        primary_key=True,
    )

    # --------------------------------------------------------
    # 2. Interaction Type
    # --------------------------------------------------------

    interaction_type: Mapped[str] = mapped_column(
        String(10),
    )

    # --------------------------------------------------------
    # 3. Timestamp
    # --------------------------------------------------------

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
