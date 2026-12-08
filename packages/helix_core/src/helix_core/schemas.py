"""Event schemas shared by every Helix service.

Every message on the event bus is one of these models. Amounts use Decimal,
never float, so prices and sizes are exact.
"""

from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class Side(StrEnum):
    """Aggressor side of a trade."""

    BUY = "buy"
    SELL = "sell"


class Tick(BaseModel):
    """One normalised market data update for one instrument.

    Published to the `md.ticks.v1` topic, keyed by `instrument`.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    instrument: str = Field(pattern=r"^[A-Z0-9]+-[A-Z0-9]+$", examples=["BTC-USD"])
    exchange_ts: datetime
    received_ts: datetime
    sequence: int = Field(ge=0)
    price: Decimal = Field(gt=0)
    size: Decimal = Field(ge=0)
    side: Side | None = None
    best_bid: Decimal | None = Field(default=None, gt=0)
    best_ask: Decimal | None = Field(default=None, gt=0)

    @field_validator("exchange_ts", "received_ts")
    @classmethod
    def must_be_timezone_aware(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("timestamps must be timezone-aware (UTC)")
        return value

    @model_validator(mode="after")
    def bid_not_above_ask(self) -> "Tick":
        if (
            self.best_bid is not None
            and self.best_ask is not None
            and self.best_bid > self.best_ask
        ):
            raise ValueError("best_bid must not be above best_ask")
        return self

    @property
    def mid(self) -> Decimal | None:
        """Mid price, when both sides of the book are known."""
        if self.best_bid is None or self.best_ask is None:
            return None
        return (self.best_bid + self.best_ask) / 2

    @property
    def latency_ms(self) -> float:
        """Exchange-to-receipt latency in milliseconds."""
        return (self.received_ts - self.exchange_ts).total_seconds() * 1000
