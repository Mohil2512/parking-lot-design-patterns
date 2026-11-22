"""Tests for SpotAllocationStrategy implementations."""

from datetime import datetime

from parking_lot.allocation import FirstAvailable, NearestToEntrance
from parking_lot.levels import Level
from parking_lot.lot import ParkingLot
from parking_lot.spots import CarSpot, LargeSpot
from parking_lot.vehicles import Car


def _make_levels_with_distances() -> list[Level]:
    level1 = Level(
        1,
        [
            CarSpot("1-C1", level=1, distance_from_entrance=30),
            CarSpot("1-C2", level=1, distance_from_entrance=10),
        ],
    )
    level2 = Level(
        2,
        [
            LargeSpot("2-L1", level=2, distance_from_entrance=5),
        ],
    )
    return [level1, level2]


def test_first_available_picks_first_in_order() -> None:
    lot = ParkingLot(_make_levels_with_distances(), allocation_strategy=FirstAvailable())
    ticket = lot.park(Car("C-1"), entry_time=datetime(2026, 1, 14, 9, 0))
    assert ticket.spot.spot_id == "1-C1"


def test_nearest_to_entrance_picks_closest_spot_across_levels() -> None:
    lot = ParkingLot(
        _make_levels_with_distances(),
        allocation_strategy=NearestToEntrance(),
    )
    t1 = lot.park(Car("C-1"), entry_time=datetime(2026, 1, 14, 9, 0))
    assert t1.spot.spot_id == "2-L1"  # distance 5

    t2 = lot.park(Car("C-2"), entry_time=datetime(2026, 1, 14, 9, 5))
    assert t2.spot.spot_id == "1-C2"  # distance 10


def test_swapping_allocation_strategy_at_runtime() -> None:
    lot = ParkingLot(_make_levels_with_distances(), allocation_strategy=FirstAvailable())
    t1 = lot.park(Car("C-1"), entry_time=datetime(2026, 1, 14, 9, 0))
    assert t1.spot.spot_id == "1-C1"

    lot.allocation_strategy = NearestToEntrance()
    t2 = lot.park(Car("C-2"), entry_time=datetime(2026, 1, 14, 9, 5))
    assert t2.spot.spot_id == "2-L1"