"""Tests for PricingStrategy implementations and swapping."""

from datetime import datetime, timedelta

from parking_lot.levels import Level
from parking_lot.lot import ParkingLot
from parking_lot.pricing import (
    FlatRatePricing,
    HourlyPricing,
    PricingStrategy,
    WeekendPricing,
)
from parking_lot.spots import CarSpot
from parking_lot.vehicles import Car


def _make_lot(strategy: PricingStrategy) -> ParkingLot:
    level = Level(1, [CarSpot("1-C1", level=1), CarSpot("1-C2", level=1)])
    return ParkingLot([level], pricing_strategy=strategy)


def test_hourly_pricing_rounds_up_partial_hours() -> None:
    lot = _make_lot(HourlyPricing(rate_per_hour=6.0))
    entry = datetime(2026, 1, 14, 10, 0, 0)  # Wednesday
    ticket = lot.park(Car("C-1"), entry_time=entry)

    fee = lot.leave(ticket, exit_time=entry + timedelta(minutes=61))
    assert fee == 12.0


def test_flat_rate_pricing_ignores_duration() -> None:
    lot = _make_lot(FlatRatePricing(flat_fee=20.0))
    entry = datetime(2026, 1, 14, 10, 0, 0)
    ticket = lot.park(Car("C-2"), entry_time=entry)

    fee = lot.leave(ticket, exit_time=entry + timedelta(hours=10))
    assert fee == 20.0


def test_weekend_pricing_applies_weekend_vs_weekday_rate() -> None:
    strategy = WeekendPricing(weekday_rate=5.0, weekend_rate=9.0)
    lot = _make_lot(strategy)

    # Wednesday 2026-01-14
    weekday_entry = datetime(2026, 1, 14, 10, 0, 0)
    t1 = lot.park(Car("WKDAY"), entry_time=weekday_entry)
    assert lot.leave(t1, exit_time=weekday_entry + timedelta(hours=2)) == 10.0

    # Saturday 2026-01-17
    weekend_entry = datetime(2026, 1, 17, 10, 0, 0)
    t2 = lot.park(Car("WKEND"), entry_time=weekend_entry)
    assert lot.leave(t2, exit_time=weekend_entry + timedelta(hours=2)) == 18.0


def test_swapping_pricing_strategy_at_runtime() -> None:
    lot = _make_lot(HourlyPricing(rate_per_hour=5.0))
    entry = datetime(2026, 1, 14, 10, 0, 0)

    t1 = lot.park(Car("C-1"), entry_time=entry)
    assert lot.leave(t1, exit_time=entry + timedelta(hours=4)) == 20.0

    lot.pricing_strategy = FlatRatePricing(flat_fee=12.0)
    t2 = lot.park(Car("C-2"), entry_time=entry)
    assert lot.leave(t2, exit_time=entry + timedelta(hours=4)) == 12.0

