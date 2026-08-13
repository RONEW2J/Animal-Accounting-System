from datetime import date
from typing import TYPE_CHECKING
from sqlalchemy import Date, ForeignKey, Integer, Numeric, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import Base

if TYPE_CHECKING:
    from src.models.animal import Animal
    from src.models.user import User


class Weighting(Base):
    __tablename__ = "weighting"
    __table_args__ = (UniqueConstraint("animal_id", "weighting_date", name="uq_animal_weighting_date"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    animal_id: Mapped[int] = mapped_column(ForeignKey("animal.id", ondelete="CASCADE"), nullable=False)
    weighting_date: Mapped[date] = mapped_column(Date, nullable=False)
    weight_kg: Mapped[float] = mapped_column(Numeric(6, 2), nullable=False)
    owner_user_id: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"), nullable=False)

    animal: Mapped["Animal"] = relationship(back_populates="weightings")
    owner: Mapped["User"] = relationship(back_populates="weightings")
