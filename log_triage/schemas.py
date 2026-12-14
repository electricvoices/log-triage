from datetime import datetime
from pydantic import BaseModel


class HourlyChange(BaseModel):
    container: str
    hour: datetime
    total: int
    prev_hour: int | None
    change: int | None


class NewError(BaseModel):
    container: str
    pattern: str
    first_seen: datetime


class NoisyError(BaseModel):
    container: str
    pattern: str
    total: int


class QuietError(BaseModel):
    container: str
    pattern: str
    yesterday_total: int
