"""Product interaction API schemas."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

# ============================================================
# 1. Accepted Interaction Types
# ============================================================

InteractionType = Literal["like", "dislike"]


# ============================================================
# 2. Interaction Request
# ============================================================


class InteractionRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    interaction_type: InteractionType


# ============================================================
# 3. Interaction Response
# ============================================================


class InteractionResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    product_id: int
    interaction_type: InteractionType
    updated_at: datetime
