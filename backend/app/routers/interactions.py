"""Product feedback API endpoints."""

from fastapi import APIRouter, HTTPException, Response, status

from backend.app.dependencies import (
    DatabaseSession,
    CurrentSession,
)
from backend.app.schemas.interaction import (
    InteractionRequest,
    InteractionResponse,
)
from backend.app.services.catalog import get_product
from backend.app.services.interactions import (
    get_interactions,
    save_interaction,
    delete_interaction,
)

router = APIRouter(
    prefix="/api/interactions",
    tags=["Interactions"],
)


# ============================================================
# 1. Retrieve Interactions
# ============================================================


@router.get(
    "",
    response_model=list[InteractionResponse],
)
def list_interactions(
    db: DatabaseSession,
    session: CurrentSession,
):

    return get_interactions(
        db=db,
        session_id=session.session_id,
    )


# ============================================================
# 2. Create or Update Interaction
# ============================================================


@router.put(
    "/{product_id}",
    response_model=InteractionResponse,
)
def update_interaction(
    product_id: int,
    interaction: InteractionRequest,
    db: DatabaseSession,
    session: CurrentSession,
):

    if get_product(db, product_id) is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found.",
        )

    return save_interaction(
        db=db,
        session_id=session.session_id,
        product_id=product_id,
        interaction_type=interaction.interaction_type,
    )


# ============================================================
# 3. Remove Interaction
# ============================================================


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_interaction(
    product_id: int,
    db: DatabaseSession,
    session: CurrentSession,
):

    delete_interaction(
        db=db,
        session_id=session.session_id,
        product_id=product_id,
    )

    return Response(
        status_code=status.HTTP_204_NO_CONTENT,
    )
