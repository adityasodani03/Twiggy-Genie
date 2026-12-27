
from sqlalchemy import (
    String,
    Integer,
    Float,
    Boolean,
    ForeignKey
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from apps.commerce_api.database.base import Base


class Dish(Base):

    __tablename__ = "dishes"

    # Original dataset ID: D0001, D0002, etc.
    id: Mapped[str] = mapped_column(
        String(10),
        primary_key=True
    )

    restaurant_id: Mapped[str] = mapped_column(
        String(10),
        ForeignKey("restaurants.id"),
        nullable=False,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
        index=True
    )

    veg_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    jain_friendly: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False
    )

    spice_level: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    price: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    prep_minutes: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    rating: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    restaurant: Mapped["Restaurant"] = relationship(
        "Restaurant",
        back_populates="dishes"
    )

    dish_allergens: Mapped[list["DishAllergen"]] = relationship(
        "DishAllergen",
        back_populates="dish",
        cascade="all, delete-orphan"
    )
