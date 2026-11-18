"""Tests for parking spots, fitting rules, and levels."""

import pytest

from parking_lot.levels import Level
from parking_lot.spots import CarSpot, LargeSpot, MotorcycleSpot, ParkingSpot, SpotSize
from parking_lot.vehicles import Car, Motorcycle, Truck


def test_parking_spot_is_abstract() -> None:
    with pytest.raises(TypeError):
        ParkingSpot("S-1", level=1)  # type: ignore[abstract]


def test_can_fit_rules() -> None:
    moto = Motorcycle("M-1")
    car = Car("C-1")
    truck = Truck("T-1")

    moto_spot = MotorcycleSpot("M1", level=1)
    car_spot = CarSpot("C1", level=1)
    large_spot = LargeSpot("L1", level=1)

    assert moto_spot.can_fit(moto) is True
    assert moto_spot.can_fit(car) is False
    assert moto_spot.can_fit(truck) is False

    assert car_spot.can_fit(moto) is True
    assert car_spot.can_fit(car) is True
    assert car_spot.can_fit(truck) is False

    assert large_spot.can_fit(moto) is True
    assert large_spot.can_fit(car) is True
    assert large_spot.can_fit(truck) is True


def test_assign_and_release_spot() -> None:
    spot = CarSpot("C1", level=1)
    car = Car("CAR-100")

    assert spot.is_free is True
    spot.assign(car)
    assert spot.is_free is False
    assert spot.vehicle is car

    with pytest.raises(ValueError, match="already occupied"):
        spot.assign(Motorcycle("M-2"))

    released = spot.release()
    assert released is car
    assert spot.is_free is True


def test_assign_incompatible_vehicle_raises() -> None:
    spot = MotorcycleSpot("M1", level=1)
    with pytest.raises(ValueError, match="cannot fit"):
        spot.assign(Truck("T-99"))


def test_level_finds_free_spot_and_counts() -> None:
    level = Level(
        1,
        [
            MotorcycleSpot("1-M1", level=1),
            CarSpot("1-C1", level=1),
            LargeSpot("1-L1", level=1),
        ],
    )

    assert level.free_spot_counts() == {
        SpotSize.MOTORCYCLE: 1,
        SpotSize.CAR: 1,
        SpotSize.LARGE: 1,
    }

    truck = Truck("T-1")
    spot_for_truck = level.find_free_spot(truck)
    assert spot_for_truck is not None
    assert spot_for_truck.spot_id == "1-L1"

    spot_for_truck.assign(truck)
    assert level.find_free_spot(truck) is None
    assert level.free_spot_counts()[SpotSize.LARGE] == 0


def test_level_rejects_spot_from_wrong_level() -> None:
    level = Level(1)
    with pytest.raises(ValueError, match="belongs to level 2"):
        level.add_spot(CarSpot("2-C1", level=2))

