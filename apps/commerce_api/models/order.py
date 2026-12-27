
import uuid

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    String,
    DateTime,
    ForeignKey,
    Numeric,
    Integer,
    Text,
    func,
    CheckConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from apps.commerce_api.database.base import Base


class Order(Base):

    __tablename__ = "orders"

    __table_args__ = (
        CheckConstraint(
            "total_amount >= 0",
            name="ck_order_total"
        ),
    )

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    restaurant_id: Mapped[str] = mapped_column(
        String(10),
        ForeignKey("restaurants.id"),
        nullable=False,
        index=True
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="PLACED",
        index=True
    )

    total_amount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    delivery_address: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    delivery_lat: Mapped[Decimal] = mapped_column(
        Numeric(10, 7),
        nullable=False
    )

    delivery_lng: Mapped[Decimal] = mapped_column(
        Numeric(10, 7),
        nullable=False
    )

    delivery_eta_minutes: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    user = relationship("User")

    restaurant = relationship("Restaurant")

    items = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan"
    )

    confirmations = relationship(
        "OrderConfirmation",
        back_populates="order"
    )

    status_events = relationship(
        "OrderStatusEvent",
        back_populates="order",
        cascade="all, delete-orphan"
    )
