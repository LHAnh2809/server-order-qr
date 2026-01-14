# app/common/schemas/pagination.py
from pydantic import BaseModel, Field
from typing import Generic, TypeVar, List

T = TypeVar("T")

class PageMeta(BaseModel):
    page: int = Field(1, ge=1)
    page_size: int = Field(20, ge=1, le=200)
    total: int = 0

class Page(Generic[T], BaseModel):
    items: List[T]
    meta: PageMeta
