
import math

from sqlalchemy import select, exists

from apps.commerce_api.database.connection import SessionLocal
from apps.commerce_api.models import (
    Restaurant,
    Dish,
    Allergen,
    DishAllergen,
    UserAllergen,
    UserProfile
)


# --------------------------------------------------
# DISTANCE AND ETA
# --------------------------------------------------

def calculate_distance(lat1, lng1, lat2, lng2):

    earth_radius = 6371

    lat1 = math.radians(lat1)
    lat2 = math.radians(lat2)

    delta_lat = math.radians(lat2 - lat1)
    delta_lng = math.radians(lng2 - lng1)

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(delta_lng / 2) ** 2
    )

    return 2 * earth_radius * math.asin(
        math.sqrt(a)
    )


def calculate_eta(distance_km, prep_minutes):

    # Estimated average delivery speed: 25 km/h.
    travel_minutes = math.ceil(
        (distance_km / 25) * 60
    )

    # Includes a 10-minute operational buffer.
    return prep_minutes + travel_minutes + 10


# --------------------------------------------------
# USER DIETARY PREFERENCES
# --------------------------------------------------

def get_user_preferences(db, user_id):

    profile = db.get(UserProfile, user_id)

    if profile is None:
        return None

    allergen_ids = db.scalars(
        select(UserAllergen.allergen_id).where(
            UserAllergen.user_id == user_id
        )
    ).all()

    allergen_names = db.scalars(
        select(Allergen.name).where(
            Allergen.id.in_(allergen_ids)
        )
    ).all() if allergen_ids else []

    return {
        "diet": profile.diet,
        "city": profile.city,
        "budget": profile.default_budget,
        "allergens": set(allergen_names)
    }


# --------------------------------------------------
# RESTAURANT SEARCH
# --------------------------------------------------

def search_restaurants(
    user_id,
    city=None,
    cuisine=None,
    min_rating=None,
    price_band=None,
    open_only=True,
    latitude=None,
    longitude=None
):

    with SessionLocal() as db:

        query = select(Restaurant)

        if city:
            query = query.where(
                Restaurant.city.ilike(f"%{city}%")
            )

        if cuisine:
            query = query.where(
                Restaurant.cuisine.ilike(f"%{cuisine}%")
            )

        if min_rating is not None:
            query = query.where(
                Restaurant.rating >= min_rating
            )

        if price_band is not None:
            query = query.where(
                Restaurant.price_band <= price_band
            )

        if open_only:
            query = query.where(
                Restaurant.is_open.is_(True)
            )

        restaurants = db.scalars(query).all()

        results = []

        for restaurant in restaurants:

            distance = None
            eta = None

            if latitude is not None and longitude is not None:

                distance = calculate_distance(
                    latitude,
                    longitude,
                    restaurant.lat,
                    restaurant.lng
                )

                # Use the shortest preparation time
                # among the restaurant's dishes.
                min_prep = db.scalar(
                    select(Dish.prep_minutes)
                    .where(
                        Dish.restaurant_id == restaurant.id
                    )
                    .order_by(Dish.prep_minutes.asc())
                    .limit(1)
                )

                if min_prep is not None:
                    eta = calculate_eta(distance, min_prep)

            results.append({
                "id": restaurant.id,
                "name": restaurant.name,
                "city": restaurant.city,
                "cuisine": restaurant.cuisine,
                "description": restaurant.description,
                "rating": restaurant.rating,
                "is_open": restaurant.is_open,
                "price_band": restaurant.price_band,
                "distance_km": (
                    round(distance, 2)
                    if distance is not None else None
                ),
                "estimated_eta_minutes": eta
            })

        if latitude is not None and longitude is not None:
            results.sort(
                key=lambda item: (
                    item["distance_km"]
                    if item["distance_km"] is not None
                    else float("inf")
                )
            )
        else:
            results.sort(
                key=lambda item: item["rating"],
                reverse=True
            )

        return results


# --------------------------------------------------
# MENU SEARCH WITH DIETARY GUARDRAILS
# --------------------------------------------------

def get_restaurant_menu(
    user_id,
    restaurant_id,
    search=None,
    max_price=None,
    only_eligible=True
):

    with SessionLocal() as db:

        preferences = get_user_preferences(db, user_id)

        if preferences is None:
            return None

        restaurant = db.get(Restaurant, restaurant_id)

        if restaurant is None:
            return None

        if only_eligible and not restaurant.is_open:
            return []

        query = select(Dish).where(
            Dish.restaurant_id == restaurant_id
        )

        if search:
            query = query.where(
                Dish.name.ilike(f"%{search}%")
            )

        budget = max_price or preferences["budget"]

        query = query.where(
            Dish.price <= budget
        )

        # Enforce dietary restrictions in backend code.
        if only_eligible:

            if preferences["diet"] in ("veg", "jain"):
                query = query.where(
                    Dish.veg_type == "veg"
                )

            if preferences["diet"] == "jain":
                query = query.where(
                    Dish.jain_friendly.is_(True)
                )

            # Exclude dishes containing ANY user allergen.
            if preferences["allergens"]:

                allergen_exists = exists(
                    select(1)
                    .select_from(DishAllergen)
                    .join(
                        Allergen,
                        Allergen.id == DishAllergen.allergen_id
                    )
                    .where(
                        DishAllergen.dish_id == Dish.id,
                        Allergen.name.in_(
                            preferences["allergens"]
                        )
                    )
                )

                query = query.where(~allergen_exists)

        dishes = db.scalars(query).all()

        results = []

        for dish in dishes:

            allergens = db.scalars(
                select(Allergen.name)
                .join(
                    DishAllergen,
                    DishAllergen.allergen_id == Allergen.id
                )
                .where(
                    DishAllergen.dish_id == dish.id
                )
            ).all()

            results.append({
                "id": dish.id,
                "restaurant_id": dish.restaurant_id,
                "name": dish.name,
                "veg_type": dish.veg_type,
                "jain_friendly": dish.jain_friendly,
                "spice_level": dish.spice_level,
                "price": dish.price,
                "prep_minutes": dish.prep_minutes,
                "rating": dish.rating,
                "allergens": allergens
            })

        return results
