"""Parking spot hierarchy and size-fitting rules."""

from abc import ABC, abstractmethod
from enum import Enum

from parking_lot.vehicles import Vehicle, VehicleType


class SpotSize(Enum):
    """Physical size categories for parking spots."""

    MOTORCYCLE = "motorcycle"
    CAR = "car"
    LARGE = "large"


class ParkingSpot(ABC):
    """Abstract base class representing a single parking spot."""

    def __init__(
        self,
        spot_id: str,
        level: int,
        distance_from_entrance: int = 0,
    ) -> None:
        if distance_from_entrance < 0:
            raise ValueError("distance_from_entrance must be non-negative.")
        self._spot_id = spot_id
        self._level = level
        self._distance_from_entrance = distance_from_entrance
        self._vehicle: Vehicle | None = None

    @property
    def spot_id(self) -> str:
        """Return the unique identifier for this spot."""
        return self._spot_id

    @property
    def level(self) -> int:
        """Return the level number where this spot is located."""
        return self._level

    @property
    def distance_from_entrance(self) -> int:
        """Return the distance metric from the lot entrance."""
        return self._distance_from_entrance

    @property
    @abstractmethod
    def size(self) -> SpotSize:
        """Return the size category of this spot."""

    @property
    def is_free(self) -> bool:
        """Return True if no vehicle is currently parked in this spot."""
        return self._vehicle is None

    @property
    def vehicle(self) -> Vehicle | None:
        """Return the currently parked vehicle, or None if free."""
        return self._vehicle

    @abstractmethod
    def can_fit(self, vehicle: Vehicle) -> bool:
        """Return True if the given vehicle fits in this spot."""

    def assign(self, vehicle: Vehicle) -> None:
        """Park a vehicle in this spot."""
        if not self.is_free:
            raise ValueError(f"Spot {self._spot_id} is already occupied.")
        if not self.can_fit(vehicle):
            raise ValueError(
                f"{vehicle.__class__.__name__} cannot fit in {self.__class__.__name__}."
            )
        self._vehicle = vehicle

    def release(self) -> Vehicle | None:
        """Free this spot and return the vehicle that was parked here."""
        parked = self._vehicle
        self._vehicle = None
        return parked

    def __repr__(self) -> str:
        status = "free" if self.is_free else f"occupied({self._vehicle})"
        return f"{self.__class__.__name__}(id={self._spot_id!r}, level={self._level}, {status})"


class MotorcycleSpot(ParkingSpot):
    """Spot sized only for motorcycles."""

    @property
    def size(self) -> SpotSize:
        return SpotSize.MOTORCYCLE

    def can_fit(self, vehicle: Vehicle) -> bool:
        return vehicle.vehicle_type == VehicleType.MOTORCYCLE


class CarSpot(ParkingSpot):
    """Spot sized for motorcycles and cars."""

    @property
    def size(self) -> SpotSize:
        return SpotSize.CAR

    def can_fit(self, vehicle: Vehicle) -> bool:
        return vehicle.vehicle_type in (VehicleType.MOTORCYCLE, VehicleType.CAR)


class LargeSpot(ParkingSpot):
    """Spot sized for motorcycles, cars, and trucks."""

    @property
    def size(self) -> SpotSize:
        return SpotSize.LARGE

    def can_fit(self, vehicle: Vehicle) -> bool:
        return vehicle.vehicle_type in (
            VehicleType.MOTORCYCLE,
            VehicleType.CAR,
            VehicleType.TRUCK,
        )

