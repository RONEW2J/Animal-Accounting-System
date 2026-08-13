from pydantic import BaseModel, ConfigDict, Field


class BreedCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    animal_type_id: int


class BreedUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    animal_type_id: int


class BreedRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    animal_type_id: int
