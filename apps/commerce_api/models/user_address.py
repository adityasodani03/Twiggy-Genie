
import uuid

from sqlalchemy import (
    String,
    ForeignKey,
    Numeric,
    Boolean
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from apps.commerce_api.database.base import Base


class UserAddress(Base):

    __tablename__ = "user_addresses"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    address: Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )

    city: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    latitude: Mapped[float] = mapped_column(
        Numeric(10, 7),
        nullable=False
    )

    longitude: Mapped[float] = mapped_column(
        Numeric(10, 7),
        nullable=False
    )

    is_default: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )

    user = relationship(
        "User",
        back_populates="addresses"
    )
