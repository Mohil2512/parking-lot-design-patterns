"""Tests for ParkingLot park, leave, and error handling."""

from datetime import datetime, timedelta

import pytest

from parking_lot.exceptions import InvalidTicketError, LotFullError
from parking_lot.levels import Level
from parking_lot.lot import ParkingLot
from parking_lot.pricing import HourlyPricing
from parking_lot.spots import CarSpot, LargeSpot, MotorcycleSpot
from parking_lot.tickets import Ticket
from parking_lot.vehicles import Car, Motorcycle, Truck


def _make_small_lot(hourly_rate: float = 5.0) -> ParkingLot:
    level1 = Level(
        1,
        [
            MotorcycleSpot("1-M1", level=1),
            CarSpot("1-C1", level=1),
        ],
    )
    level2 = Level(
        2,
        [
            LargeSpot("2-L1", level=2),
        ],
    )
    return ParkingLot([level1, level2], pricing_strategy=HourlyPricing(hourly_rate))


def test_park_and_leave_frees_spot_and_calculates_fee() -> None:
    lot = _make_small_lot(hourly_rate=4.0)
    entry = datetime(2026, 1, 10, 9, 0, 0)
    car = Car("ABC-123")

    ticket = lot.park(car, entry_time=entry)
    assert ticket.spot.spot_id == "1-C1"
    assert ticket.spot.is_free is False

    fee = lot.leave(ticket, exit_time=entry + timedelta(hours=2, minutes=15))
    assert fee == 12.0  # 3 rounded-up hours * 4.0
    assert ticket.spot.is_free is True
    assert ticket.exit_time == entry + timedelta(hours=2, minutes=15)


def test_lot_full_raises_error() -> None:
    lot = _make_small_lot()
    entry = datetime(2026, 1, 10, 9, 0, 0)

    lot.park(Truck("T-1"), entry_time=entry)
    with pytest.raises(LotFullError):
        lot.park(Truck("T-2"), entry_time=entry)


def test_invalid_or_reused_ticket_raises() -> None:
    lot = _make_small_lot()
    entry = datetime(2026, 1, 10, 9, 0, 0)

    ticket = lot.park(Motorcycle("M-1"), entry_time=entry)
    lot.leave(ticket, exit_time=entry + timedelta(hours=1))

    with pytest.raises(InvalidTicketError):
        lot.leave(ticket, exit_time=entry + timedelta(hours=2))

    fake_ticket = Ticket(
        ticket_id="nonexistent",
        vehicle=Car("X-1"),
        spot=CarSpot("1-C1", level=1),
        entry_time=entry,
    )
    with pytest.raises(InvalidTicketError):
        lot.leave(fake_ticket, exit_time=entry + timedelta(hours=1))


def test_exit_before_entry_raises() -> None:
    lot = _make_small_lot()
    entry = datetime(2026, 1, 10, 9, 0, 0)
    ticket = lot.park(Car("C-1"), entry_time=entry)

    with pytest.raises(ValueError, match="earlier than entry_time"):
        lot.leave(ticket, exit_time=entry - timedelta(minutes=5))
