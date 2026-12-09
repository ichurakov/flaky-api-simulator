import datetime

from pydantic import BaseModel, Field, computed_field

from app.util.date_util import utc_now


class RandomResult(BaseModel):
    status_code: int
    message: str
    requested_at: datetime.datetime = Field(default_factory=utc_now)
    responded_at: datetime.datetime = Field(default_factory=utc_now)

    @computed_field
    @property
    def delay_ms(self) -> float:
        return (self.responded_at - self.requested_at).total_seconds() * 1000
