
from pydantic import BaseModel


class RestaurantResponse(BaseModel):
    id: str
    name: str
    city: str
    cuisine: str
    description: str | None
    rating: float
    is_open: bool
    price_band: int
    distance_km: float | None = None
    estimated_eta_minutes: int | None = None


class DishResponse(BaseModel):
    id: str
    restaurant_id: str
    name: str
    veg_type: str
    jain_friendly: bool
    spice_level: int
    price: int
    prep_minutes: int
    rating: float
    allergens: list[str]
