"""Vehicle hierarchy and Factory for creating vehicles."""

from abc import ABC, abstractmethod
from enum import Enum


class VehicleType(Enum):
    """Supported vehicle categories."""

    MOTORCYCLE = "motorcycle"
    CAR = "car"
    TRUCK = "truck"


class Vehicle(ABC):
    """Abstract base class for all vehicles entering the parking lot."""

    def __init__(self, license_plate: str) -> None:
        cleaned = license_plate.strip()
        if not cleaned:
            raise ValueError("License plate must not be empty.")
        self._license_plate = cleaned

    @property
    def license_plate(self) -> str:
        """Return the vehicle's license plate."""
        return self._license_plate

    @property
    @abstractmethod
    def vehicle_type(self) -> VehicleType:
        """Return the category of this vehicle."""

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(license_plate={self._license_plate!r})"


class Motorcycle(Vehicle):
    """Two-wheeled motor vehicle."""

    @property
    def vehicle_type(self) -> VehicleType:
        return VehicleType.MOTORCYCLE


class Car(Vehicle):
    """Standard passenger car."""

    @property
    def vehicle_type(self) -> VehicleType:
        return VehicleType.CAR


class Truck(Vehicle):
    """Large commercial or cargo truck."""

    @property
    def vehicle_type(self) -> VehicleType:
        return VehicleType.TRUCK


class VehicleFactory:
    """Factory that creates Vehicle instances from a type string."""

    _REGISTRY: dict[str, type[Vehicle]] = {
        VehicleType.MOTORCYCLE.value: Motorcycle,
        VehicleType.CAR.value: Car,
        VehicleType.TRUCK.value: Truck,
    }

    @classmethod
    def register(cls, vehicle_type: str, vehicle_cls: type[Vehicle]) -> None:
        """Register a new vehicle type so new subclasses can be added without modifying create()."""
        cls._REGISTRY[vehicle_type.strip().lower()] = vehicle_cls

    @classmethod
    def create(cls, vehicle_type: str, license_plate: str) -> Vehicle:
        """Create and return a Vehicle subclass matching the given type string."""
        key = vehicle_type.strip().lower()
        vehicle_cls = cls._REGISTRY.get(key)
        if vehicle_cls is None:
            supported = ", ".join(sorted(cls._REGISTRY))
            raise ValueError(
                f"Unknown vehicle type {vehicle_type!r}. Supported types: {supported}."
            )
        return vehicle_cls(license_plate)

