
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


DietType = Literal[
    "veg",
    "jain",
    "eggetarian",
    "nonveg"
]


class EvaluationProfile(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    diet: DietType

    allergens: list[str] = Field(
        default_factory=list,
        max_length=50
    )

    city: str = Field(
        min_length=1,
        max_length=100
    )

    budget: int = Field(
        default=500,
        ge=1,
        le=200000
    )


class TokenResponse(BaseModel):

    access_token: str

    token_type: str = "bearer"

    expires_in: int


class UserProfileResponse(BaseModel):

    user_id: str

    city: str

    diet: str

    allergens: list[str]

    budget: int
