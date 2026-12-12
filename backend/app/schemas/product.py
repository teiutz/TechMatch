"""Product API response schemas."""

from typing import Literal

from pydantic import BaseModel, ConfigDict

# ============================================================
# 1. Product Response
# ============================================================


class ProductResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    # Product identity
    product_id: int
    product_name: str
    brand: str
    device_type: Literal["Laptop", "Desktop"]
    device_category: str | None

    # Pricing
    price_ron: float
    price_currency: str

    # Processor
    cpu_brand: str
    cpu_family: str
    cpu_series: str
    cpu_model: str
    cpu_core_count_resolved: float | None

    # Graphics
    gpu_brand: str
    gpu_series: str
    gpu_model: str
    gpu_type: str
    gpu_variant: str
    gpu_vram_gb: float | None
    has_dedicated_gpu: int

    # Memory and storage
    ram_gb: int
    ram_type: str | None
    storage_gb: int

    # Operating system
    operating_system: str
    os_type: str

    # Display
    display_width_px: float | None
    display_height_px: float | None
    display_size_inch: float | None
    display_megapixels: float | None

    # Portability
    weight_kg: float | None
    weight_type: str | None

    # Benchmarks
    cpu_benchmark_score: float
    gpu_benchmark_score: float

    # Retail information
    retailer: str | None
    product_url: str | None
    availability: str | None
    warranty_years: float | None

    # Data provenance
    source_dataset: str
    cpu_benchmark_match_type: str
    gpu_benchmark_match_type: str


# ============================================================
# 2. Paginated Product Response
# ============================================================


class ProductListResponse(BaseModel):

    items: list[ProductResponse]
    total: int
    page: int
    page_size: int


# ============================================================
# 3. Catalog Filter Options
# ============================================================


class ProductFilterOptions(BaseModel):

    device_types: list[str]
    brands: list[str]
    cpu_brands: list[str]
    gpu_brands: list[str]
    gpu_types: list[str]
    os_types: list[str]

    ram_options: list[int]
    storage_options: list[int]

    min_price: float
    max_price: float
