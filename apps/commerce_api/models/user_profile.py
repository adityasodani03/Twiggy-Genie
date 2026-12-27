
from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from apps.commerce_api.database.base import Base


class UserProfile(Base):

    __tablename__ = "user_profiles"

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True
    )

    city: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    diet: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="veg"
    )

    default_budget: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=500
    )

    user = relationship(
        "User",
        back_populates="profile"
    )
