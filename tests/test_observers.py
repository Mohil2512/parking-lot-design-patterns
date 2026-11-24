"""Tests for Observer pattern implementations."""

from datetime import datetime, timedelta
from io import StringIO
import sys

from parking_lot.allocation import FirstAvailable
from parking_lot.lot import ParkingLot
from parking_lot.observers import DisplayBoard, LogObserver
from parking_lot.pricing import HourlyPricing
from parking_lot.spots import CarSpot, LargeSpot, MotorcycleSpot
from parking_lot.vehicles import Car, Motorcycle, Truck
from parking_lot.levels import Level


def _make_lot_with_observers() -> tuple[ParkingLot, DisplayBoard, LogObserver]:
    level1 = Level(
        1,
        [
            MotorcycleSpot("1-M1", level=1, distance_from_entrance=5),
            CarSpot("1-C1", level=1, distance_from_entrance=10),
        ],
    )
    level2 = Level(
        2,
        [
            LargeSpot("2-L1", level=2, distance_from_entrance=15),
        ],
    )
    board = DisplayBoard()
    logger = LogObserver()
    lot = ParkingLot(
        [level1, level2],
        pricing_strategy=HourlyPricing(rate_per_hour=5.0),
        allocation_strategy=FirstAvailable(),
        observers=[board, logger],
    )
    return lot, board, logger


def test_display_board_updates_on_park_and_leave() -> None:
    lot, board, _ = _make_lot_with_observers()
    entry = datetime(2026, 1, 14, 9, 0, 0)

    # Board is initialized with current lot state (all spots free)
    assert board._free_counts == {
        1: {"car": 1, "large": 0, "motorcycle": 1},
        2: {"car": 0, "large": 1, "motorcycle": 0},
    }

    # Park a car
    ticket = lot.park(Car("CAR-1"), entry_time=entry)
    assert board._free_counts == {
        1: {"car": 0, "large": 0, "motorcycle": 1},
        2: {"car": 0, "large": 1, "motorcycle": 0},
    }

    # Leave
    lot.leave(ticket, exit_time=entry + timedelta(hours=2))
    assert board._free_counts == {
        1: {"car": 1, "large": 0, "motorcycle": 1},
        2: {"car": 0, "large": 1, "motorcycle": 0},
    }


def test_display_board_show_formats_correctly() -> None:
    lot, board, _ = _make_lot_with_observers()
    entry = datetime(2026, 1, 14, 9, 0, 0)

    lot.park(Car("CAR-1"), entry_time=entry)
    output = board.show()

    assert "Parking Lot Display Board" in output
    assert "Level 1" in output
    assert "Level 2" in output


def test_log_observer_outputs_on_park() -> None:
    lot, _, logger = _make_lot_with_observers()
    entry = datetime(2026, 1, 14, 9, 0, 0)

    old_stdout = sys.stdout
    sys.stdout = captured = StringIO()
    try:
        lot.park(Motorcycle("MOTO-1"), entry_time=entry)
        output = captured.getvalue()
    finally:
        sys.stdout = old_stdout

    assert "[LOG]" in output
    assert "MOTO-1" in output
    assert "parked" in output


def test_log_observer_outputs_on_leave_with_fee() -> None:
    lot, _, logger = _make_lot_with_observers()
    entry = datetime(2026, 1, 14, 9, 0, 0)

    ticket = lot.park(Car("CAR-1"), entry_time=entry)

    old_stdout = sys.stdout
    sys.stdout = captured = StringIO()
    try:
        fee = lot.leave(ticket, exit_time=entry + timedelta(hours=3))
        output = captured.getvalue()
    finally:
        sys.stdout = old_stdout

    assert "[LOG]" in output
    assert "CAR-1" in output
    assert "left" in output
    assert f"${fee:.2f}" in output


def test_multiple_observers_receive_events() -> None:
    lot, board, logger = _make_lot_with_observers()
    entry = datetime(2026, 1, 14, 9, 0, 0)

    ticket = lot.park(Truck("TRUCK-1"), entry_time=entry)
    lot.leave(ticket, exit_time=entry + timedelta(hours=1))

    assert board._free_counts[2]["large"] == 1


def test_add_observer_at_runtime() -> None:
    level = Level(1, [CarSpot("1-C1", level=1), CarSpot("1-C2", level=1)])
    lot = ParkingLot([level], pricing_strategy=HourlyPricing())
    board = DisplayBoard()

    entry = datetime(2026, 1, 14, 9, 0, 0)
    lot.park(Car("CAR-1"), entry_time=entry)

    lot.add_observer(board)
    assert board._free_counts == {1: {"car": 1, "large": 0, "motorcycle": 0}}

    lot.park(Car("CAR-2"), entry_time=entry)
    assert board._free_counts == {1: {"car": 0, "large": 0, "motorcycle": 0}}