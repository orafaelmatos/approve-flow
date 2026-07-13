from __future__ import annotations

from decimal import Decimal
import re
from typing import Annotated, Generic, TypeVar

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, field_serializer

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_email_address(value: str) -> str:
    normalized = value.strip().lower()
    if not EMAIL_PATTERN.match(normalized):
        raise ValueError("value is not a valid email address")

    local_part, _, domain = normalized.rpartition("@")
    if not local_part or not domain or domain.startswith(".") or domain.endswith(".") or ".." in domain:
        raise ValueError("value is not a valid email address")

    return normalized


EmailAddress = Annotated[str, AfterValidator(validate_email_address)]


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class UserSummary(ORMModel):
    id: str
    name: str
    email: str
    role: str
    department: str


class PaginationMeta(BaseModel):
    page: int
    page_size: int
    total: int


T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    meta: PaginationMeta


class MoneyModel(ORMModel):
    @field_serializer("*", when_used="json")
    def serialize_decimal(self, value: object) -> object:
        if isinstance(value, Decimal):
            return float(value)
        return value


class SearchParams(BaseModel):
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=10, ge=1, le=100)
    search: str | None = None
