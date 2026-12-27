
from sqlalchemy.orm import configure_mappers

from apps.commerce_api.database.base import Base

from apps.commerce_api.models import (
    User,
    UserProfile,
    UserAddress,
    Restaurant,
    Dish,
    Allergen,
    UserAllergen,
    DishAllergen,
    Cart,
    CartItem,
    Order,
    OrderItem,
    OrderConfirmation,
    OrderStatusEvent
)


def test_all_models_registered():

    expected_tables = {
        "users",
        "user_profiles",
        "user_addresses",
        "restaurants",
        "dishes",
        "allergens",
        "user_allergens",
        "dish_allergens",
        "carts",
        "cart_items",
        "orders",
        "order_items",
        "order_confirmations",
        "order_status_events"
    }

    assert expected_tables.issubset(
        set(Base.metadata.tables.keys())
    )


def test_relationship_configuration():

    configure_mappers()

    assert User.profile is not None
    assert User.addresses is not None
    assert User.user_allergens is not None
    assert User.carts is not None

    assert Restaurant.dishes is not None
    assert Dish.restaurant is not None

    assert Cart.items is not None
    assert CartItem.cart is not None

    assert Order.items is not None
    assert Order.confirmations is not None
    assert Order.status_events is not None

    assert OrderConfirmation.order is not None


def test_original_dataset_ids():

    assert Restaurant.__table__.c.id.type.length == 10
    assert Dish.__table__.c.id.type.length == 10


def test_confirmation_security_fields():

    confirmation = OrderConfirmation.__table__

    assert "token_hash" in confirmation.columns
    assert "expires_at" in confirmation.columns
    assert "consumed_at" in confirmation.columns
    assert "cart_version" in confirmation.columns
