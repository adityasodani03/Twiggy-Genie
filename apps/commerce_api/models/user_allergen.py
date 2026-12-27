
from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from apps.commerce_api.database.base import Base


class UserAllergen(Base):

    __tablename__ = "user_allergens"

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True
    )

    allergen_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("allergens.id", ondelete="CASCADE"),
        primary_key=True
    )

    allergen: Mapped["Allergen"] = relationship(
        "Allergen",
        back_populates="user_allergens"
    )

    user = relationship(
    "User",
    back_populates="user_allergens"
    )
