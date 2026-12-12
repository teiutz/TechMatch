"""Anonymous session API schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

# ============================================================
# 1. Session Response
# ============================================================


class SessionResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    session_id: UUID
    created_at: datetime
