from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from src.models.enums import SexEnum


class AnimalCreate(BaseModel):
    inventory_number: str = Field(min_length=1, max_length=50)
    sex: SexEnum
    name: str | None = None
    arrival_date: date
    arrival_age_months: int = Field(ge=0)
    breed_id: int
    parent_id: int | None = None


class AnimalUpdate(BaseModel):
    inventory_number: str = Field(min_length=1, max_length=50)
    sex: SexEnum
    name: str | None = None
    arrival_date: date
    arrival_age_months: int = Field(ge=0)
    breed_id: int
    parent_id: int | None = None


class AnimalRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    inventory_number: str
    sex: SexEnum
    name: str | None
    arrival_date: date
    arrival_age_months: int
    breed_id: int
    parent_id: int | None
