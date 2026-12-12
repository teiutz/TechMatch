"""Questionnaire preference API schemas."""

from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)

# ============================================================
# 1. Accepted Questionnaire Values
# ============================================================

DeviceType = Literal["Laptop", "Desktop"]

Workload = Literal[
    "Office and study",
    "Everyday use",
    "Gaming",
    "Photo editing",
    "Video editing and 3D",
    "Programming",
    "AI and ML",
]

Intensity = Literal[
    "Basic",
    "Moderate",
    "Intensive",
]

Priority = Literal[
    "High performance",
    "Affordable price",
    "Price-performance balance",
    "Portability",
    "Display size and resolution",
    "RAM and storage",
]

Portability = Literal[
    "Very important",
    "Important",
    "Moderately important",
]

DisplaySize = Literal[
    "Compact",
    "Standard",
    "Large",
]

Resolution = Literal["FHD", "QHD", "4K"]

OperatingSystem = Literal[
    "Windows",
    "macOS",
    "Linux",
    "ChromeOS",
    "Self-install",
]

CPUBrand = Literal["Intel", "AMD", "Apple", "Qualcomm"]

GPUBrand = Literal[
    "NVIDIA",
    "AMD",
    "Intel",
    "Apple",
    "Qualcomm",
]

GPUType = Literal["integrated", "dedicated"]

PositiveInteger = Annotated[int, Field(gt=0)]

# ============================================================
# 2. Technical Preferences and Requirements
# ============================================================


class CategoricalPreferences(BaseModel):

    model_config = ConfigDict(extra="forbid")

    brand: list[str] = Field(default_factory=list)
    os_type: list[OperatingSystem] = Field(default_factory=list)
    cpu_brand: list[CPUBrand] = Field(default_factory=list)
    gpu_brand: list[GPUBrand] = Field(default_factory=list)
    gpu_type: list[GPUType] = Field(default_factory=list)


class NumericalRequirements(BaseModel):

    model_config = ConfigDict(extra="forbid")

    ram_gb: PositiveInteger | None = None
    storage_gb: PositiveInteger | None = None
    gpu_vram_gb: PositiveInteger | None = None
    display_megapixels: Annotated[float, Field(gt=0)] | None = None


# ============================================================
# 3. Questionnaire Preferences
# ============================================================


class PreferencesRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False,
    )

    # Basic requirements
    device_type: DeviceType | None = None

    budget: float | None = Field(
        default=None,
        gt=0,
    )

    budget_flexibility: Literal[0.0, 0.1, 0.2] = 0.0

    # Intended usage
    workloads: dict[Workload, Intensity] = Field(
        min_length=1,
    )

    priorities: list[Priority] = Field(
        default_factory=list,
        max_length=2,
    )

    # Categorical preferences and requirements
    categorical_preferences: CategoricalPreferences = Field(
        default_factory=CategoricalPreferences,
    )

    categorical_requirements: CategoricalPreferences = Field(
        default_factory=CategoricalPreferences,
    )

    numerical_requirements: NumericalRequirements = Field(
        default_factory=NumericalRequirements,
    )

    # Laptop preferences
    portability: Portability | None = None
    display_size: DisplaySize | None = None

    # Technical preferences
    preferred_ram: PositiveInteger | None = None
    preferred_storage: PositiveInteger | None = None
    preferred_vram: PositiveInteger | None = None
    preferred_resolution: Resolution | None = None

    # --------------------------------------------------------
    # Questionnaire Validation
    # --------------------------------------------------------

    @model_validator(mode="after")
    def validate_preferences(self):

        if len(self.priorities) != len(set(self.priorities)):
            raise ValueError("Duplicate priorities are not allowed.")

        price_performance_priorities = {
            "High performance",
            "Affordable price",
            "Price-performance balance",
        }

        selected = set(self.priorities)

        if len(selected & price_performance_priorities) > 1:
            raise ValueError("Select only one price-performance priority.")

        if self.budget is None and self.budget_flexibility != 0:
            raise ValueError("Budget flexibility requires a budget.")

        if self.device_type == "Desktop":
            if (
                self.portability is not None
                or self.display_size is not None
                or self.preferred_resolution is not None
                or self.numerical_requirements.display_megapixels is not None
                or selected
                & {
                    "Portability",
                    "Display size and resolution",
                }
            ):
                raise ValueError(
                    "Laptop preferences cannot be applied "
                    "to desktop-only recommendations."
                )

        if self.categorical_requirements.gpu_type == ["integrated"]:
            if (
                self.preferred_vram is not None
                or self.numerical_requirements.gpu_vram_gb is not None
            ):
                raise ValueError(
                    "VRAM requirements cannot be combined "
                    "with integrated-only graphics."
                )

        return self

    # --------------------------------------------------------
    # Recommendation Engine Input
    # --------------------------------------------------------

    def to_kb_preferences(self) -> dict:

        return self.model_dump(
            exclude_none=True,
            exclude_defaults=True,
        )


# ============================================================
# 4. Questionnaire Options
# ============================================================


class PreferenceOptionsResponse(BaseModel):

    device_types: list[DeviceType]
    workloads: list[Workload]
    intensities: list[Intensity]
    priorities: list[Priority]

    budget_flexibilities: list[float]

    operating_systems: list[OperatingSystem]

    portability_options: list[Portability]
    display_sizes: list[DisplaySize]
    resolutions: list[Resolution]

    brands: list[str]
    cpu_brands: list[CPUBrand]
    gpu_brands: list[GPUBrand]
    gpu_types: list[GPUType]

    ram_options: list[int]
    storage_options: list[int]
    vram_options: list[int]
