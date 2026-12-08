from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st
from pydantic import ValidationError

from helix_core import Side, Tick

NOW = datetime(2026, 12, 7, 12, 0, tzinfo=UTC)


def make_tick(**overrides: Any) -> Tick:
    fields: dict[str, Any] = {
        "instrument": "BTC-USD",
        "exchange_ts": NOW,
        "received_ts": NOW + timedelta(milliseconds=40),
        "sequence": 1,
        "price": Decimal("97000.50"),
        "size": Decimal("0.25"),
        "side": Side.BUY,
        "best_bid": Decimal("97000.00"),
        "best_ask": Decimal("97001.00"),
    }
    fields.update(overrides)
    return Tick(**fields)


def test_valid_tick() -> None:
    tick = make_tick()
    assert tick.mid == Decimal("97000.50")
    assert tick.latency_ms == pytest.approx(40)


def test_tick_is_immutable() -> None:
    tick = make_tick()
    with pytest.raises(ValidationError):
        tick.price = Decimal("1")  # type: ignore[misc]


@pytest.mark.parametrize("price", [Decimal("0"), Decimal("-1")])
def test_rejects_non_positive_price(price: Decimal) -> None:
    with pytest.raises(ValidationError):
        make_tick(price=price)


def test_rejects_naive_timestamp() -> None:
    with pytest.raises(ValidationError, match="timezone-aware"):
        make_tick(exchange_ts=datetime(2026, 12, 7, 12, 0))  # noqa: DTZ001


def test_rejects_crossed_book() -> None:
    with pytest.raises(ValidationError, match="best_bid"):
        make_tick(best_bid=Decimal("97002"), best_ask=Decimal("97001"))


@pytest.mark.parametrize("instrument", ["btc-usd", "BTCUSD", "BTC/USD", ""])
def test_rejects_badly_formed_instrument(instrument: str) -> None:
    with pytest.raises(ValidationError):
        make_tick(instrument=instrument)


def test_rejects_unknown_fields() -> None:
    with pytest.raises(ValidationError):
        make_tick(venue="coinbase")


def test_mid_is_none_without_both_sides() -> None:
    assert make_tick(best_bid=None).mid is None


@given(
    bid=st.decimals(min_value="0.01", max_value="1000000", places=2),
    spread=st.decimals(min_value="0", max_value="1000", places=2),
)
def test_mid_always_sits_inside_the_spread(bid: Decimal, spread: Decimal) -> None:
    tick = make_tick(best_bid=bid, best_ask=bid + spread)
    assert tick.mid is not None
    assert bid <= tick.mid <= bid + spread


def test_round_trips_through_json() -> None:
    tick = make_tick()
    assert Tick.model_validate_json(tick.model_dump_json()) == tick
