"""Общие схемы, используемые несколькими доменами."""
from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class Page(BaseModel, Generic[T]):
    """Страница результатов с метаданными пагинации."""

    items: list[T]
    total: int
    limit: int
    offset: int
