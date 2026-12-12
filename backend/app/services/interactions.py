"""Product feedback management."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models import Interaction
from backend.app.schemas.interaction import InteractionType

# ============================================================
# 1. Retrieve Interactions
# ============================================================


def get_interactions(
    db: Session,
    session_id: UUID,
) -> list[Interaction]:

    query = (
        select(Interaction)
        .where(Interaction.session_id == session_id)
        .order_by(
            Interaction.updated_at.desc(),
            Interaction.product_id.asc(),
        )
    )

    return list(db.scalars(query).all())


# ============================================================
# 2. Create or Update Interaction
# ============================================================


def save_interaction(
    db: Session,
    session_id: UUID,
    product_id: int,
    interaction_type: InteractionType,
) -> Interaction:

    interaction = db.get(
        Interaction,
        (session_id, product_id),
    )

    if interaction is None:
        interaction = Interaction(
            session_id=session_id,
            product_id=product_id,
            interaction_type=interaction_type,
        )

        db.add(interaction)

    else:
        interaction.interaction_type = interaction_type

    db.commit()
    db.refresh(interaction)

    return interaction


# ============================================================
# 3. Delete Interaction
# ============================================================


def delete_interaction(
    db: Session,
    session_id: UUID,
    product_id: int,
) -> None:

    interaction = db.get(
        Interaction,
        (session_id, product_id),
    )

    if interaction is not None:
        db.delete(interaction)
        db.commit()


# ============================================================
# 4. Retrieve Recommendation Feedback
# ============================================================


def get_feedback_ids(
    db: Session,
    session_id: UUID,
) -> tuple[list[int], list[int]]:

    interactions = get_interactions(db, session_id)

    liked_ids = [
        interaction.product_id
        for interaction in interactions
        if interaction.interaction_type == "like"
    ]

    disliked_ids = [
        interaction.product_id
        for interaction in interactions
        if interaction.interaction_type == "dislike"
    ]

    return liked_ids, disliked_ids
