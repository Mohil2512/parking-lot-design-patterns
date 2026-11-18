"""Tests for vehicles and VehicleFactory."""

import pytest

from parking_lot.vehicles import (
    Car,
    Motorcycle,
    Truck,
    Vehicle,
    VehicleFactory,
    VehicleType,
)


def test_vehicle_is_abstract() -> None:
    with pytest.raises(TypeError):
        Vehicle("ABC-123")  # type: ignore[abstract]


def test_vehicle_subclasses_have_expected_types() -> None:
    moto = Motorcycle("MOTO-1")
    car = Car("CAR-1")
    truck = Truck("TRUCK-1")

    assert moto.vehicle_type == VehicleType.MOTORCYCLE
    assert car.vehicle_type == VehicleType.CAR
    assert truck.vehicle_type == VehicleType.TRUCK
    assert moto.license_plate == "MOTO-1"


@pytest.mark.parametrize(
    ("raw_type", "expected_cls"),
    [
        ("motorcycle", Motorcycle),
        ("CAR", Car),
        ("  Truck  ", Truck),
    ],
)
def test_factory_creates_expected_vehicle(
    raw_type: str, expected_cls: type[Vehicle]
) -> None:
    vehicle = VehicleFactory.create(raw_type, "XYZ-999")
    assert isinstance(vehicle, expected_cls)
    assert vehicle.license_plate == "XYZ-999"


def test_factory_rejects_unknown_type() -> None:
    with pytest.raises(ValueError, match="Unknown vehicle type"):
        VehicleFactory.create("bus", "BUS-1")


def test_empty_license_plate_raises() -> None:
    with pytest.raises(ValueError, match="License plate"):
        Car("   ")

