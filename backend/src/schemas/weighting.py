from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class WeightingCreate(BaseModel):
    animal_id: int
    weighting_date: date
    weight_kg: float = Field(gt=0)
    owner_user_id: int | None = None


class WeightingUpdate(BaseModel):
    animal_id: int
    weighting_date: date
    weight_kg: float = Field(gt=0)
    owner_user_id: int | None = None


class WeightingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    animal_id: int
    weighting_date: date
    weight_kg: float
    owner_user_id: int
