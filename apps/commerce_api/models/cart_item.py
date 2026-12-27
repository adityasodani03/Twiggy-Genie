
import uuid

from decimal import Decimal

from sqlalchemy import (
    String,
    Integer,
    ForeignKey,
    Numeric,
    UniqueConstraint,
    CheckConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from apps.commerce_api.database.base import Base


class CartItem(Base):

    __tablename__ = "cart_items"

    __table_args__ = (
        UniqueConstraint(
            "cart_id",
            "dish_id",
            name="uq_cart_dish"
        ),
        CheckConstraint(
            "quantity > 0",
            name="ck_cart_item_quantity"
        ),
        CheckConstraint(
            "unit_price >= 0",
            name="ck_cart_item_price"
        )
    )

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    cart_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("carts.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    dish_id: Mapped[str] = mapped_column(
        String(10),
        ForeignKey("dishes.id"),
        nullable=False
    )

    quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1
    )

    unit_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    cart = relationship(
        "Cart",
        back_populates="items"
    )

    dish = relationship("Dish")
