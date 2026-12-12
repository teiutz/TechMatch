"""Product catalog initialization."""

import logging
from pathlib import Path

import pandas as pd
from sqlalchemy import select, func
from sqlalchemy.orm import Session


from backend.app.database import SessionLocal
from backend.app.models import Product
from backend.app.schemas.product import ProductFilterOptions

# ============================================================
# 1. Configuration
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[3]

PRODUCTS_PATH = PROJECT_ROOT / "data" / "products_final_features.csv"

logger = logging.getLogger(__name__)


# ============================================================
# 2. Prepare Product Records
# ============================================================


def load_product_records(
    csv_path: Path = PRODUCTS_PATH,
) -> list[dict]:

    products = pd.read_csv(csv_path)

    # Select only columns defined in the database model.
    columns = list(Product.__table__.columns.keys())

    missing_columns = set(columns) - set(products.columns)

    if missing_columns:
        raise ValueError(f"Missing product columns: {sorted(missing_columns)}")

    products = products[columns].copy()

    # Validate product identifiers.
    if products.empty:
        raise ValueError("Product catalog is empty.")

    if products["product_id"].isna().any():
        raise ValueError("Missing product IDs.")

    if not products["product_id"].is_unique:
        raise ValueError("Duplicate product IDs.")

    # Convert missing values to None for PostgreSQL.
    products = products.astype(object).where(
        products.notna(),
        None,
    )

    return products.to_dict(orient="records")


# ============================================================
# 3. Initialize Product Catalog
# ============================================================


def initialize_catalog() -> int:

    with SessionLocal.begin() as db:

        product_count = db.scalar(select(func.count()).select_from(Product))

        if product_count:
            logger.info(
                "Product catalog already initialized: %s products.",
                product_count,
            )
            return product_count

        records = load_product_records()

        db.add_all([Product(**record) for record in records])

    logger.info(
        "Imported %s products into PostgreSQL.",
        len(records),
    )

    return len(records)


# ============================================================
# 4. Retrieve Product Catalog
# ============================================================


def load_products() -> pd.DataFrame:

    with SessionLocal() as db:
        products = pd.read_sql(
            select(Product.__table__).order_by(Product.product_id),
            con=db.connection(),
        )

    return products


# ============================================================
# Product Catalog Queries
# ============================================================


def get_product(
    db: Session,
    product_id: int,
) -> Product | None:

    return db.get(Product, product_id)


def get_products(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    search: str | None = None,
    device_type: str | None = None,
    brands: list[str] | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    min_ram: int | None = None,
    min_storage: int | None = None,
    gpu_type: str | None = None,
    os_types: list[str] | None = None,
    cpu_brands: list[str] | None = None,
    gpu_brands: list[str] | None = None,
    sort_by: str = "price_asc",
) -> tuple[list[Product], int]:

    query = select(Product)

    # Search
    if search:
        query = query.where(
            Product.product_name.icontains(
                search.strip(),
                autoescape=True,
            )
        )

    # Categorical filters
    if device_type:
        query = query.where(Product.device_type == device_type)

    if brands:
        query = query.where(Product.brand.in_(brands))

    if gpu_type:
        query = query.where(Product.gpu_type == gpu_type)

    if os_types:
        query = query.where(Product.os_type.in_(os_types))

    if cpu_brands:
        query = query.where(Product.cpu_brand.in_(cpu_brands))

    if gpu_brands:
        query = query.where(Product.gpu_brand.in_(gpu_brands))

    # Numerical filters
    if min_price is not None:
        query = query.where(Product.price_ron >= min_price)

    if max_price is not None:
        query = query.where(Product.price_ron <= max_price)

    if min_ram is not None:
        query = query.where(Product.ram_gb >= min_ram)

    if min_storage is not None:
        query = query.where(Product.storage_gb >= min_storage)

    # Count matching products before pagination
    count_query = select(func.count()).select_from(query.subquery())

    total = db.scalar(count_query) or 0

    # Sorting
    sort_options = {
        "price_asc": Product.price_ron.asc(),
        "price_desc": Product.price_ron.desc(),
        "cpu_desc": Product.cpu_benchmark_score.desc(),
        "gpu_desc": Product.gpu_benchmark_score.desc(),
        "ram_desc": Product.ram_gb.desc(),
    }

    query = query.order_by(
        sort_options[sort_by],
        Product.product_id.asc(),
    )

    # Pagination
    query = query.offset((page - 1) * page_size).limit(page_size)

    products = list(db.scalars(query).all())

    return products, total


# ============================================================
# Catalog Filter Options
# ============================================================


def get_filter_options(
    db: Session,
) -> ProductFilterOptions:

    def distinct_values(column):

        query = select(column).where(column.is_not(None)).distinct().order_by(column)

        return list(db.scalars(query).all())

    min_price, max_price = db.execute(
        select(
            func.min(Product.price_ron),
            func.max(Product.price_ron),
        )
    ).one()

    return ProductFilterOptions(
        device_types=distinct_values(Product.device_type),
        brands=distinct_values(Product.brand),
        cpu_brands=distinct_values(Product.cpu_brand),
        gpu_brands=distinct_values(Product.gpu_brand),
        gpu_types=distinct_values(Product.gpu_type),
        os_types=distinct_values(Product.os_type),
        ram_options=distinct_values(Product.ram_gb),
        storage_options=distinct_values(Product.storage_gb),
        min_price=min_price,
        max_price=max_price,
    )
