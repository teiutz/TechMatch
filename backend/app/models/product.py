"""Product catalog database model."""

from sqlalchemy import Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database import Base


class Product(Base):
    __tablename__ = "products"

    # --------------------------------------------------------
    # 1. Product Identity
    # --------------------------------------------------------

    product_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=False,
    )

    product_name: Mapped[str] = mapped_column(Text)
    brand: Mapped[str] = mapped_column(String(100))
    device_type: Mapped[str] = mapped_column(String(20))
    device_category: Mapped[str | None] = mapped_column(String(100))

    # --------------------------------------------------------
    # 2. Pricing
    # --------------------------------------------------------

    price_ron: Mapped[float] = mapped_column(Float)
    price_currency: Mapped[str] = mapped_column(String(10))

    # --------------------------------------------------------
    # 3. Processor Specifications
    # --------------------------------------------------------

    cpu_brand: Mapped[str] = mapped_column(String(100))
    cpu_family: Mapped[str] = mapped_column(String(100))
    cpu_series: Mapped[str] = mapped_column(String(100))
    cpu_model: Mapped[str] = mapped_column(String(150))

    cpu_core_count_resolved: Mapped[float | None] = mapped_column(Float)

    # --------------------------------------------------------
    # 4. Graphics Specifications
    # --------------------------------------------------------

    gpu_brand: Mapped[str] = mapped_column(String(100))
    gpu_series: Mapped[str] = mapped_column(String(100))
    gpu_model: Mapped[str] = mapped_column(String(150))
    gpu_type: Mapped[str] = mapped_column(String(30))
    gpu_variant: Mapped[str] = mapped_column(String(50))

    gpu_vram_gb: Mapped[float | None] = mapped_column(Float)
    has_dedicated_gpu: Mapped[int] = mapped_column(Integer)

    # --------------------------------------------------------
    # 5. Memory and Storage
    # --------------------------------------------------------

    ram_gb: Mapped[int] = mapped_column(Integer)
    ram_type: Mapped[str | None] = mapped_column(String(50))
    storage_gb: Mapped[int] = mapped_column(Integer)

    # --------------------------------------------------------
    # 6. Operating System
    # --------------------------------------------------------

    operating_system: Mapped[str] = mapped_column(String(100))
    os_type: Mapped[str] = mapped_column(String(50))

    # --------------------------------------------------------
    # 7. Display Specifications
    # --------------------------------------------------------

    display_width_px: Mapped[float | None] = mapped_column(Float)
    display_height_px: Mapped[float | None] = mapped_column(Float)
    display_size_inch: Mapped[float | None] = mapped_column(Float)
    display_megapixels: Mapped[float | None] = mapped_column(Float)

    # --------------------------------------------------------
    # 8. Portability
    # --------------------------------------------------------

    weight_kg: Mapped[float | None] = mapped_column(Float)
    weight_type: Mapped[str | None] = mapped_column(String(50))

    # --------------------------------------------------------
    # 9. Performance Benchmarks
    # --------------------------------------------------------

    cpu_benchmark_score: Mapped[float] = mapped_column(Float)
    gpu_benchmark_score: Mapped[float] = mapped_column(Float)

    # --------------------------------------------------------
    # 10. Retail Information
    # --------------------------------------------------------

    retailer: Mapped[str | None] = mapped_column(String(100))
    product_url: Mapped[str | None] = mapped_column(Text)
    availability: Mapped[str | None] = mapped_column(String(100))
    warranty_years: Mapped[float | None] = mapped_column(Float)

    # --------------------------------------------------------
    # 11. Data Provenance
    # --------------------------------------------------------

    source_dataset: Mapped[str] = mapped_column(String(100))
    cpu_benchmark_match_type: Mapped[str] = mapped_column(String(100))
    gpu_benchmark_match_type: Mapped[str] = mapped_column(String(100))
