"""Spot allocation strategies for choosing where a vehicle parks."""

from abc import ABC, abstractmethod
from collections.abc import Sequence

from parking_lot.levels import Level
from parking_lot.spots import ParkingSpot
from parking_lot.vehicles import Vehicle


class SpotAllocationStrategy(ABC):
    """Abstract strategy for selecting a free spot for a vehicle."""

    @abstractmethod
    def allocate(
        self, levels: Sequence[Level], vehicle: Vehicle
    ) -> ParkingSpot | None:
        """Return a suitable free ParkingSpot, or None if the lot is full."""


class FirstAvailable(SpotAllocationStrategy):
    """Selects the first matching free spot scanning levels in order."""

    def allocate(
        self, levels: Sequence[Level], vehicle: Vehicle
    ) -> ParkingSpot | None:
        for level in levels:
            spot = level.find_free_spot(vehicle)
            if spot is not None:
                return spot
        return None


class NearestToEntrance(SpotAllocationStrategy):
    """Selects the suitable free spot with the smallest distance_from_entrance."""

    def allocate(
        self, levels: Sequence[Level], vehicle: Vehicle
    ) -> ParkingSpot | None:
        candidates = [
            spot
            for level in levels
            for spot in level.free_spots()
            if spot.can_fit(vehicle)
        ]
        if not candidates:
            return None
        return min(candidates, key=lambda spot: (spot.distance_from_entrance, spot.level))