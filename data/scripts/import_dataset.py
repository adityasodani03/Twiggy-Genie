
import json
import csv
import logging

from pathlib import Path

from sqlalchemy import select, func

from apps.commerce_api.database.connection import SessionLocal

from apps.commerce_api.models import (
    Restaurant,
    Dish,
    Allergen,
    DishAllergen
)


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "twiggy_genie_v1"
)

RESTAURANTS_JSON = DATA_DIR / "restaurants.json"
DISHES_JSON = DATA_DIR / "dishes.json"

RESTAURANTS_CSV = DATA_DIR / "restaurants.csv"
DISHES_CSV = DATA_DIR / "dishes.csv"


logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# LOAD JSON DATA
# --------------------------------------------------

def load_json(file_path: Path):

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset file not found: {file_path}"
        )

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def extract_records(data, filename):

    # Support JSON arrays and common object wrappers.
    if isinstance(data, list):
        return data

    if isinstance(data, dict):

        for key in (
            "restaurants",
            "dishes",
            "data",
            "records"
        ):
            if isinstance(data.get(key), list):
                return data[key]

    raise ValueError(
        f"Unexpected JSON structure in {filename}"
    )


# --------------------------------------------------
# VALIDATE CSV AND JSON CONSISTENCY
# --------------------------------------------------

def validate_csv_ids(csv_path, json_records, entity):

    with csv_path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        csv_records = list(csv.DictReader(file))

    json_ids = {
        str(record["id"])
        for record in json_records
    }

    csv_ids = {
        str(record["id"])
        for record in csv_records
    }

    if len(csv_ids) != len(csv_records):
        raise ValueError(
            f"Duplicate IDs found in {csv_path.name}"
        )

    if json_ids != csv_ids:
        raise ValueError(
            f"{entity}: CSV and JSON IDs do not match"
        )

    logger.info(
        "%s CSV/JSON validation passed: %s records",
        entity,
        len(json_ids)
    )


# --------------------------------------------------
# DATA VALIDATION
# --------------------------------------------------

def validate_dataset(restaurants, dishes):

    if len(restaurants) != 120:
        raise ValueError(
            f"Expected 120 restaurants, found {len(restaurants)}"
        )

    if len(dishes) != 3000:
        raise ValueError(
            f"Expected 3000 dishes, found {len(dishes)}"
        )

    restaurant_ids = {
        str(record["id"])
        for record in restaurants
    }

    dish_ids = [
        str(record["id"])
        for record in dishes
    ]

    if len(restaurant_ids) != len(restaurants):
        raise ValueError("Duplicate restaurant IDs detected")

    if len(set(dish_ids)) != len(dish_ids):
        raise ValueError("Duplicate dish IDs detected")

    for restaurant in restaurants:

        required = [
            "id",
            "name",
            "city",
            "cuisine",
            "lat",
            "lng",
            "rating",
            "open_hours",
            "is_open",
            "price_band"
        ]

        for field in required:
            if field not in restaurant:
                raise ValueError(
                    f"Restaurant {restaurant.get('id')} "
                    f"missing field: {field}"
                )

    for dish in dishes:

        required = [
            "id",
            "restaurant_id",
            "name",
            "veg_type",
            "jain_friendly",
            "spice_level",
            "allergens",
            "price",
            "prep_minutes",
            "rating"
        ]

        for field in required:
            if field not in dish:
                raise ValueError(
                    f"Dish {dish.get('id')} "
                    f"missing field: {field}"
                )

        if str(dish["restaurant_id"]) not in restaurant_ids:
            raise ValueError(
                f"Invalid restaurant reference: {dish['id']}"
            )

        if not isinstance(dish["allergens"], list):
            raise ValueError(
                f"Allergens must be a list: {dish['id']}"
            )

        if dish["veg_type"] not in {
            "veg", "nonveg", "egg"
        }:
            raise ValueError(
                f"Invalid veg_type: {dish['id']}"
            )

        if int(dish["price"]) < 0:
            raise ValueError(
                f"Invalid price: {dish['id']}"
            )

        if int(dish["spice_level"]) < 0:
            raise ValueError(
                f"Invalid spice level: {dish['id']}"
            )

    logger.info("Dataset validation passed")


# --------------------------------------------------
# DATABASE INSERTION
# --------------------------------------------------

def import_dataset():

    logger.info("Starting Twiggy Genie dataset import")

    restaurant_data = extract_records(
        load_json(RESTAURANTS_JSON),
        "restaurants.json"
    )

    dish_data = extract_records(
        load_json(DISHES_JSON),
        "dishes.json"
    )

    # Validate CSV files against JSON.
    validate_csv_ids(
        RESTAURANTS_CSV,
        restaurant_data,
        "Restaurants"
    )

    validate_csv_ids(
        DISHES_CSV,
        dish_data,
        "Dishes"
    )

    validate_dataset(
        restaurant_data,
        dish_data
    )

    # Collect unique allergens.
    allergen_names = sorted({
        allergen.strip().lower()
        for dish in dish_data
        for allergen in dish["allergens"]
        if isinstance(allergen, str) and allergen.strip()
    })

    if not allergen_names:
        raise ValueError("No allergens found in dataset")

    logger.info(
        "Unique allergens found: %s",
        len(allergen_names)
    )

    # All operations happen inside one transaction.
    with SessionLocal.begin() as session:

        existing_counts = {
            "restaurants": session.scalar(
                select(func.count()).select_from(Restaurant)
            ),
            "dishes": session.scalar(
                select(func.count()).select_from(Dish)
            ),
            "allergens": session.scalar(
                select(func.count()).select_from(Allergen)
            ),
            "dish_allergens": session.scalar(
                select(func.count()).select_from(DishAllergen)
            )
        }

        if any(existing_counts.values()):
            raise RuntimeError(
                "Catalogue tables are not empty. "
                f"Existing records: {existing_counts}. "
                "Import cancelled to prevent duplicates."
            )

        # 1. Insert restaurants.
        restaurants = [
            Restaurant(
                id=str(item["id"]),
                name=item["name"],
                city=item["city"],
                cuisine=item["cuisine"],
                description=item.get("description"),
                lat=float(item["lat"]),
                lng=float(item["lng"]),
                rating=float(item["rating"]),
                open_hours=item["open_hours"],
                is_open=bool(item["is_open"]),
                price_band=int(item["price_band"])
            )
            for item in restaurant_data
        ]

        session.add_all(restaurants)
        session.flush()

        logger.info("Inserted 120 restaurants")

        # 2. Insert unique allergens.
        allergens = [
            Allergen(name=name)
            for name in allergen_names
        ]

        session.add_all(allergens)
        session.flush()

        allergen_map = {
            allergen.name: allergen.id
            for allergen in session.scalars(
                select(Allergen)
            ).all()
        }

        # 3. Insert dishes.
        dishes = [
            Dish(
                id=str(item["id"]),
                restaurant_id=str(item["restaurant_id"]),
                name=item["name"],
                veg_type=item["veg_type"],
                jain_friendly=bool(item["jain_friendly"]),
                spice_level=int(item["spice_level"]),
                price=int(item["price"]),
                prep_minutes=int(item["prep_minutes"]),
                rating=float(item["rating"])
            )
            for item in dish_data
        ]

        session.add_all(dishes)
        session.flush()

        logger.info("Inserted 3000 dishes")

        # 4. Create dish-allergen mappings.
        mappings = []

        for item in dish_data:

            for allergen_name in item["allergens"]:

                if not isinstance(allergen_name, str):
                    raise ValueError(
                        f"Invalid allergen in dish {item['id']}"
                    )

                normalized_name = allergen_name.strip().lower()

                if not normalized_name:
                    continue

                if normalized_name not in allergen_map:
                    raise ValueError(
                        f"Unknown allergen: {normalized_name}"
                    )

                mappings.append(
                    DishAllergen(
                        dish_id=str(item["id"]),
                        allergen_id=allergen_map[normalized_name]
                    )
                )

        session.add_all(mappings)
        session.flush()

        logger.info(
            "Inserted %s dish-allergen relationships",
            len(mappings)
        )

    # Transaction committed successfully.
    logger.info("Dataset import completed successfully")


# --------------------------------------------------
# ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    try:
        import_dataset()

    except Exception:
        logger.exception("Dataset import failed")
        raise
