
import uuid

from datetime import datetime

from sqlalchemy import (
    String,
    DateTime,
    ForeignKey,
    func,
    Text
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from apps.commerce_api.database.base import Base


class OrderStatusEvent(Base):

    __tablename__ = "order_status_events"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    order_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    previous_status: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True
    )

    new_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    changed_by: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="system"
    )

    remarks: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )

    order = relationship(
        "Order",
        back_populates="status_events"
    )
