
from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from apps.commerce_api.database.base import Base


class Allergen(Base):

    __tablename__ = "allergens"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
        index=True
    )

    dish_allergens: Mapped[list["DishAllergen"]] = relationship(
        "DishAllergen",
        back_populates="allergen"
    )

    user_allergens: Mapped[list["UserAllergen"]] = relationship(
        "UserAllergen",
        back_populates="allergen"
    )
