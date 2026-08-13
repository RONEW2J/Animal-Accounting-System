from pydantic import BaseModel, ConfigDict, Field


class AnimalTypeCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class AnimalTypeUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class AnimalTypeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
