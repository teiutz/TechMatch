"""User questionnaire preference management."""

from sqlalchemy.orm import Session

from backend.app.models import UserSession
from backend.app.schemas.preferences import PreferencesRequest

from typing import get_args

from sqlalchemy import select

from backend.app.models import Product

from backend.app.schemas.preferences import (
    PreferenceOptionsResponse,
    DeviceType,
    Workload,
    Intensity,
    Priority,
    OperatingSystem,
    Portability,
    DisplaySize,
    Resolution,
    CPUBrand,
    GPUBrand,
    GPUType,
)

# ============================================================
# 1. Retrieve Preferences
# ============================================================


def get_preferences(
    session: UserSession,
) -> PreferencesRequest | None:

    if not session.preferences:
        return None

    return PreferencesRequest.model_validate(session.preferences)


# ============================================================
# 2. Save Preferences
# ============================================================


def save_preferences(
    db: Session,
    session: UserSession,
    preferences: PreferencesRequest,
) -> PreferencesRequest:

    session.preferences = preferences.model_dump(mode="json")

    db.commit()

    return preferences


# ============================================================
# 3. Questionnaire Options
# ============================================================


def get_preference_options(
    db: Session,
) -> PreferenceOptionsResponse:

    brands = list(
        db.scalars(select(Product.brand).distinct().order_by(Product.brand)).all()
    )

    return PreferenceOptionsResponse(
        device_types=list(get_args(DeviceType)),
        workloads=list(get_args(Workload)),
        intensities=list(get_args(Intensity)),
        priorities=list(get_args(Priority)),
        budget_flexibilities=[0.0, 0.1, 0.2],
        operating_systems=list(get_args(OperatingSystem)),
        portability_options=list(get_args(Portability)),
        display_sizes=list(get_args(DisplaySize)),
        resolutions=list(get_args(Resolution)),
        brands=brands,
        cpu_brands=list(get_args(CPUBrand)),
        gpu_brands=list(get_args(GPUBrand)),
        gpu_types=list(get_args(GPUType)),
        ram_options=[8, 16, 32, 64],
        storage_options=[256, 512, 1000, 2000],
        vram_options=[4, 6, 8, 12, 16, 24],
    )
