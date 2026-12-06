from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DocumentCreate(BaseModel):
    number: str = Field(min_length=1)
    title: str = Field(min_length=1)
    sender: str = Field(min_length=1)


class DocumentResponse(DocumentCreate):
    id: int
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ResolutionCreate(BaseModel):
    text: str = Field(min_length=1)
    responsible: str = Field(min_length=1)


class ResolutionResponse(ResolutionCreate):
    id: int
    document_id: int

    model_config = ConfigDict(from_attributes=True)


class StatusUpdate(BaseModel):
    status: str
