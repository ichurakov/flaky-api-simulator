from datetime import datetime, timezone

from sqlalchemy import (
    Integer,
    DateTime, Float
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class History(Base):
    __tablename__ = "history"

    id: Mapped[int] = mapped_column(primary_key=True)

    request_identifier: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True
    )

    body: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True
    )

    http_status: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    delay_ms: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    requested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        index=True
    )

    responded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )
