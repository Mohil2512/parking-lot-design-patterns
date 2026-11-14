"""Parking level that groups and manages parking spots."""

from parking_lot.spots import ParkingSpot, SpotSize
from parking_lot.vehicles import Vehicle


class Level:
    """Represents a single floor/level in the parking lot."""

    def __init__(
        self,
        level_number: int,
        spots: list[ParkingSpot] | None = None,
    ) -> None:
        self._level_number = level_number
        self._spots: list[ParkingSpot] = []
        if spots:
            for spot in spots:
                self.add_spot(spot)

    @property
    def level_number(self) -> int:
        """Return the floor/level number."""
        return self._level_number

    @property
    def spots(self) -> tuple[ParkingSpot, ...]:
        """Return an immutable view of all spots on this level."""
        return tuple(self._spots)

    def add_spot(self, spot: ParkingSpot) -> None:
        """Add a spot belonging to this level."""
        if spot.level != self._level_number:
            raise ValueError(
                f"Spot {spot.spot_id} belongs to level {spot.level}, "
                f"cannot add to level {self._level_number}."
            )
        self._spots.append(spot)

    def free_spots(self) -> list[ParkingSpot]:
        """Return all currently free spots on this level."""
        return [spot for spot in self._spots if spot.is_free]

    def find_free_spot(self, vehicle: Vehicle) -> ParkingSpot | None:
        """Return the first free spot on this level that can fit the vehicle."""
        for spot in self._spots:
            if spot.is_free and spot.can_fit(vehicle):
                return spot
        return None

    def free_spot_counts(self) -> dict[SpotSize, int]:
        """Return the number of free spots per spot size on this level."""
        counts: dict[SpotSize, int] = {size: 0 for size in SpotSize}
        for spot in self._spots:
            if spot.is_free:
                counts[spot.size] += 1
        return counts

