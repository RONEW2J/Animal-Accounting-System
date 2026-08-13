from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import Base

if TYPE_CHECKING:
    from src.models.animal import Animal
    from src.models.animal_type import AnimalType


class Breed(Base):
    __tablename__ = "breed"
    __table_args__ = (UniqueConstraint("name", "animal_type_id", name="uq_breed_name_type"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    animal_type_id: Mapped[int] = mapped_column(ForeignKey("animal_type.id", ondelete="RESTRICT"), nullable=False)

    animal_type: Mapped["AnimalType"] = relationship(back_populates="breeds")
    animals: Mapped[list["Animal"]] = relationship(back_populates="breed")
