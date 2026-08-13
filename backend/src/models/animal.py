from typing import Optional
from typing import TYPE_CHECKING
from datetime import date
from sqlalchemy import Date, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import Base
from src.models.enums import SexEnum

if TYPE_CHECKING:
    from src.models.breed import Breed
    from src.models.weighting import Weighting


class Animal(Base):
    __tablename__ = "animal"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    inventory_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    sex: Mapped[SexEnum] = mapped_column(Enum(SexEnum), nullable=False)
    name: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    arrival_date: Mapped[date] = mapped_column(Date, nullable=False)
    arrival_age_months: Mapped[int] = mapped_column(Integer, nullable=False)
    breed_id: Mapped[int] = mapped_column(ForeignKey("breed.id", ondelete="RESTRICT"), nullable=False)
    parent_id: Mapped[Optional[int]] = mapped_column(ForeignKey("animal.id", ondelete="SET NULL"), nullable=True)

    breed: Mapped["Breed"] = relationship(back_populates="animals")
    parent: Mapped[Optional["Animal"]] = relationship(remote_side=[id])
    weightings: Mapped[list["Weighting"]] = relationship(back_populates="animal")
