
from fastapi import APIRouter, Depends, HTTPException, Query

from apps.commerce_api.models import User
from apps.commerce_api.security.dependencies import get_current_user
from apps.commerce_api.services.restaurant_service import (
    search_restaurants,
    get_restaurant_menu,
    get_user_preferences
)
from apps.commerce_api.schemas.restaurant import (
    RestaurantResponse,
    DishResponse
)
from apps.commerce_api.database.connection import SessionLocal


router = APIRouter(
    prefix="/restaurants",
    tags=["Restaurant Discovery"]
)


@router.get("/", response_model=list[RestaurantResponse])
def list_restaurants(
    city: str | None = None,
    cuisine: str | None = None,
    min_rating: float | None = Query(None, ge=0, le=5),
    price_band: int | None = Query(None, ge=1, le=5),
    open_only: bool = True,
    latitude: float | None = Query(None, ge=-90, le=90),
    longitude: float | None = Query(None, ge=-180, le=180),
    current_user: User = Depends(get_current_user)
):

    with SessionLocal() as db:
        preferences = get_user_preferences(
            db,
            current_user.id
        )

    if preferences is None:
        raise HTTPException(
            status_code=404,
            detail="User profile not found"
        )

    selected_city = city or preferences["city"]

    results = search_restaurants(
        user_id=current_user.id,
        city=selected_city,
        cuisine=cuisine,
        min_rating=min_rating,
        price_band=price_band,
        open_only=open_only,
        latitude=latitude,
        longitude=longitude
    )

    return results


@router.get("/{restaurant_id}/menu", response_model=list[DishResponse])
def restaurant_menu(
    restaurant_id: str,
    search: str | None = None,
    max_price: int | None = Query(None, ge=0),
    current_user: User = Depends(get_current_user)
):

    results = get_restaurant_menu(
        user_id=current_user.id,
        restaurant_id=restaurant_id,
        search=search,
        max_price=max_price
    )

    if results is None:
        raise HTTPException(
            status_code=404,
            detail="Restaurant or user profile not found"
        )

    return results


@router.get("/{restaurant_id}")
def restaurant_details(
    restaurant_id: str,
    current_user: User = Depends(get_current_user)
):

    results = search_restaurants(
        user_id=current_user.id,
        open_only=False
    )

    restaurant = next(
        (
            item for item in results
            if item["id"] == restaurant_id
        ),
        None
    )

    if restaurant is None:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    return restaurant
