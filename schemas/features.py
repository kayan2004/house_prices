from pydantic import BaseModel, Field, field_validator
from pathlib import Path
import json


FEATURE_CONSTRAINTS_PATH =  Path("model/feature_constraints.json")
FEATURE_CONSTRAINTS = json.loads(FEATURE_CONSTRAINTS_PATH.read_text(encoding="utf-8"))

def categorical_values(field_name: str):
    return tuple(FEATURE_CONSTRAINTS[field_name]["values"])


def numeric_limits(field_name: str):
    limits = FEATURE_CONSTRAINTS[field_name]
    return int(limits["min"]), int(limits["max"])

OVERALL_QUAL_MIN, OVERALL_QUAL_MAX = numeric_limits("OverallQual")
GR_LIV_AREA_MIN, GR_LIV_AREA_MAX = numeric_limits("GrLivArea")
GARAGE_CARS_MIN, GARAGE_CARS_MAX = numeric_limits("GarageCars")
FIRST_FLR_SF_MIN, FIRST_FLR_SF_MAX = numeric_limits("1stFlrSF")
YEAR_BUILT_MIN, YEAR_BUILT_MAX = numeric_limits("YearBuilt")
FULL_BATH_MIN, FULL_BATH_MAX = numeric_limits("FullBath")
TOTAL_ROOMS_MIN, TOTAL_ROOMS_MAX = numeric_limits("TotRmsAbvGrd")
YEAR_REMOD_ADD_MIN, YEAR_REMOD_ADD_MAX = numeric_limits("YearRemodAdd")
NEIGHBORHOOD_VALUES = set(categorical_values("Neighborhood"))
QUALITY_VALUES = set(categorical_values("ExterQual"))


class RequiredHouseFeatures(BaseModel):
    Neighborhood: str
    ExterQual: str
    KitchenQual: str
    BsmtQual: str
    OverallQual: int = Field(ge=OVERALL_QUAL_MIN, le=OVERALL_QUAL_MAX)
    GrLivArea: int = Field(ge=GR_LIV_AREA_MIN, le=GR_LIV_AREA_MAX)
    GarageCars: int = Field(ge=GARAGE_CARS_MIN, le=GARAGE_CARS_MAX)
    FirstFlrSF: int = Field(ge=FIRST_FLR_SF_MIN, le=FIRST_FLR_SF_MAX)
    YearBuilt: int = Field(ge=YEAR_BUILT_MIN, le=YEAR_BUILT_MAX)
    FullBath: int = Field(ge=FULL_BATH_MIN, le=FULL_BATH_MAX)
    TotRmsAbvGrd: int = Field(ge=TOTAL_ROOMS_MIN, le=TOTAL_ROOMS_MAX)
    YearRemodAdd: int = Field(ge=YEAR_REMOD_ADD_MIN, le=YEAR_REMOD_ADD_MAX)

    @field_validator("Neighborhood")
    @classmethod
    def validate_neighborhood(cls, value: str) -> str:
        if value not in NEIGHBORHOOD_VALUES:
            raise ValueError(f"Neighborhood must be one of: {sorted(NEIGHBORHOOD_VALUES)}")
        return value

    @field_validator("ExterQual", "KitchenQual", "BsmtQual")
    @classmethod
    def validate_quality(cls, value: str) -> str:
        if value not in QUALITY_VALUES:
            raise ValueError(f"Quality must be one of: {sorted(QUALITY_VALUES)}")
        return value


class OptionalHouseFeatures(BaseModel):
    Neighborhood: str | None = None
    ExterQual: str | None = None
    KitchenQual: str | None = None
    BsmtQual: str | None = None
    OverallQual: int | None = Field(default=None, ge=OVERALL_QUAL_MIN, le=OVERALL_QUAL_MAX)
    GrLivArea: int | None = Field(default=None, ge=GR_LIV_AREA_MIN, le=GR_LIV_AREA_MAX)
    GarageCars: int | None = Field(default=None, ge=GARAGE_CARS_MIN, le=GARAGE_CARS_MAX)
    FirstFlrSF: int | None = Field(default=None, ge=FIRST_FLR_SF_MIN, le=FIRST_FLR_SF_MAX)
    YearBuilt: int | None = Field(default=None, ge=YEAR_BUILT_MIN, le=YEAR_BUILT_MAX)
    FullBath: int | None = Field(default=None, ge=FULL_BATH_MIN, le=FULL_BATH_MAX)
    TotRmsAbvGrd: int | None = Field(default=None, ge=TOTAL_ROOMS_MIN, le=TOTAL_ROOMS_MAX)
    YearRemodAdd: int | None = Field(default=None, ge=YEAR_REMOD_ADD_MIN, le=YEAR_REMOD_ADD_MAX)

    @field_validator("Neighborhood")
    @classmethod
    def validate_optional_neighborhood(cls, value: str | None) -> str | None:
        if value is not None and value not in NEIGHBORHOOD_VALUES:
            raise ValueError(f"Neighborhood must be one of: {sorted(NEIGHBORHOOD_VALUES)}")
        return value

    @field_validator("ExterQual", "KitchenQual", "BsmtQual")
    @classmethod
    def validate_optional_quality(cls, value: str | None) -> str | None:
        if value is not None and value not in QUALITY_VALUES:
            raise ValueError(f"Quality must be one of: {sorted(QUALITY_VALUES)}")
        return value
