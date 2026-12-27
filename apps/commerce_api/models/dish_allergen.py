
from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from apps.commerce_api.database.base import Base


class DishAllergen(Base):

    __tablename__ = "dish_allergens"

    dish_id: Mapped[str] = mapped_column(
        String(10),
        ForeignKey("dishes.id", ondelete="CASCADE"),
        primary_key=True
    )

    allergen_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("allergens.id", ondelete="CASCADE"),
        primary_key=True
    )

    dish: Mapped["Dish"] = relationship(
        "Dish",
        back_populates="dish_allergens"
    )

    allergen: Mapped["Allergen"] = relationship(
        "Allergen",
        back_populates="dish_allergens"
    )
