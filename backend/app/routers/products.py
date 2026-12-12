"""Product catalog API endpoints."""

from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Query, Request

from backend.app.dependencies import DatabaseSession
from backend.app.schemas.product import (
    ProductResponse,
    ProductListResponse,
)
from backend.app.services.catalog import (
    get_product,
    get_products,
)
from backend.app.schemas.product import ProductFilterOptions
from backend.app.services.catalog import get_filter_options

from backend.app.schemas.recommendation import (
    RecommendationResponse,
)

from backend.app.services.recommendations import (
    get_similar_products,
)

router = APIRouter(
    prefix="/api/products",
    tags=["Products"],
)


# ============================================================
# 1. Browse Product Catalog
# ============================================================


@router.get(
    "",
    response_model=ProductListResponse,
)
def list_products(
    db: DatabaseSession,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    search: Annotated[str | None, Query(max_length=200)] = None,
    device_type: Literal["Laptop", "Desktop"] | None = None,
    brands: Annotated[list[str] | None, Query()] = None,
    min_price: Annotated[float | None, Query(ge=0)] = None,
    max_price: Annotated[float | None, Query(gt=0)] = None,
    min_ram: Annotated[int | None, Query(gt=0)] = None,
    min_storage: Annotated[int | None, Query(gt=0)] = None,
    gpu_type: Literal["integrated", "dedicated"] | None = None,
    os_types: Annotated[list[str] | None, Query()] = None,
    cpu_brands: Annotated[list[str] | None, Query()] = None,
    gpu_brands: Annotated[list[str] | None, Query()] = None,
    sort_by: Literal[
        "price_asc",
        "price_desc",
        "cpu_desc",
        "gpu_desc",
        "ram_desc",
    ] = "price_asc",
):

    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(
            status_code=422,
            detail="Minimum price cannot exceed maximum price.",
        )

    products, total = get_products(
        db=db,
        page=page,
        page_size=page_size,
        search=search,
        device_type=device_type,
        brands=brands,
        min_price=min_price,
        max_price=max_price,
        min_ram=min_ram,
        min_storage=min_storage,
        gpu_type=gpu_type,
        os_types=os_types,
        sort_by=sort_by,
        cpu_brands=cpu_brands,
        gpu_brands=gpu_brands,
    )

    return ProductListResponse(
        items=[ProductResponse.model_validate(product) for product in products],
        total=total,
        page=page,
        page_size=page_size,
    )


# ============================================================
# 2. Catalog Filter Options
# ============================================================


@router.get(
    "/filters",
    response_model=ProductFilterOptions,
)
def retrieve_filter_options(db: DatabaseSession):

    return get_filter_options(db)


# ============================================================
# 3. Product Details
# ============================================================


@router.get(
    "/{product_id}",
    response_model=ProductResponse,
)
def retrieve_product(
    product_id: int,
    db: DatabaseSession,
):

    product = get_product(db, product_id)

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found.",
        )

    return product


# ============================================================
# 4. Similar Products
# ============================================================


@router.get(
    "/{product_id}/similar",
    response_model=RecommendationResponse,
)
def retrieve_similar_products(
    product_id: int,
    request: Request,
    db: DatabaseSession,
    top_n: Annotated[int, Query(ge=1, le=50)] = 10,
):

    if get_product(db, product_id) is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found.",
        )

    return get_similar_products(
        products=request.app.state.products,
        feature_matrices=request.app.state.feature_matrices,
        product_id=product_id,
        top_n=top_n,
    )
