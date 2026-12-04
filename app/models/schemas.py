"""Pydantic schemas — request/response DTOs for specimen data."""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class Category(str, Enum):
    """Biological classification of the specimen."""
    insect = "insect"
    arachnid = "arachnid"
    myriapod = "myriapod"


class DangerLevel(str, Enum):
    """How dangerous the specimen is to humans."""
    harmless = "harmless"
    mildly_dangerous = "mildly-dangerous"
    dangerous = "dangerous"
    unknown = "unknown"


# --- Specimen Schemas ---

class SpecimenCreate(BaseModel):
    """Request body for adding a new specimen (POST)."""
    common_name: str = Field(..., min_length=1, max_length=255, examples=["Honeybee"])
    scientific_name: str | None = Field(default=None, max_length=255, examples=["Apis mellifera"])
    category: Category = Field(default=Category.insect, examples=["insect"])
    description: str = Field(..., min_length=1, examples=["A flying insect known for producing honey."])
    habitat: str | None = Field(default=None, max_length=500, examples=["Meadows, gardens, forests"])
    diet: str | None = Field(default=None, max_length=500, examples=["Nectar, pollen"])
    region: str | None = Field(default=None, max_length=255, examples=["Worldwide"])
    danger_level: DangerLevel = Field(default=DangerLevel.unknown, examples=["mildly-dangerous"])
    source: str | None = Field(default=None, max_length=500, examples=["https://en.wikipedia.org/wiki/Honey_bee"])


class SpecimenResponse(BaseModel):
    """Response body for a specimen."""
    id: str
    common_name: str
    scientific_name: str | None
    category: Category
    description: str
    habitat: str | None
    diet: str | None
    region: str | None
    danger_level: DangerLevel
    source: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class SpecimenList(BaseModel):
    """Paginated list of specimens."""
    items: list[SpecimenResponse]
    total: int


# --- Query Schemas ---

class QueryRequest(BaseModel):
    """Request body for querying specimens."""
    question: str = Field(..., min_length=1, max_length=2000, examples=["Which insects are dangerous?"])


class QueryResponse(BaseModel):
    """Response from a query — simple keyword search for now."""
    question: str
    answer: str
    sources: list[SpecimenResponse]


# --- Smart Add Schema ---

class SmartAddRequest(BaseModel):
    """Just provide a name — the LLM fills in the rest."""
    common_name: str = Field(..., min_length=1, max_length=255, examples=["Firefly"])
