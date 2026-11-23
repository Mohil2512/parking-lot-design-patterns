"""Observer pattern for parking lot events."""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Protocol

from parking_lot.tickets import Ticket
from parking_lot.vehicles import Vehicle
from parking_lot.spots import ParkingSpot


class LotEvent(Protocol):
    """Protocol for lot events that observers can handle."""
    event_type: str
    timestamp: datetime
    vehicle: Vehicle
    spot: ParkingSpot
    ticket: Ticket | None


class Observer(ABC):
    """Abstract observer that reacts to parking lot events."""

    @abstractmethod
    def on_vehicle_parked(self, vehicle: Vehicle, spot: ParkingSpot, ticket: Ticket) -> None:
        """Called when a vehicle successfully parks."""

    @abstractmethod
    def on_vehicle_left(self, vehicle: Vehicle, spot: ParkingSpot, ticket: Ticket, fee: float) -> None:
        """Called when a vehicle leaves the lot."""


class DisplayBoard:
    """Display board showing free spots per level. Updated on park/leave events."""

    def __init__(self) -> None:
        self._free_counts: dict[int, dict[str, int]] = {}

    def update_from_lot(self, lot) -> None:
        """Refresh the board from the current lot state."""
        self._free_counts = {}
        for level in lot.levels:
            counts = level.free_spot_counts()
            self._free_counts[level.level_number] = {size.value: count for size, count in counts.items()}

    def on_vehicle_parked(self, vehicle: Vehicle, spot: ParkingSpot, ticket: Ticket) -> None:
        level_num = spot.level
        size_key = spot.size.value
        if level_num in self._free_counts and size_key in self._free_counts[level_num]:
            self._free_counts[level_num][size_key] = max(0, self._free_counts[level_num][size_key] - 1)

    def on_vehicle_left(self, vehicle: Vehicle, spot: ParkingSpot, ticket: Ticket, fee: float) -> None:
        level_num = spot.level
        size_key = spot.size.value
        if level_num not in self._free_counts:
            self._free_counts[level_num] = {}
        self._free_counts[level_num][size_key] = self._free_counts[level_num].get(size_key, 0) + 1

    def show(self) -> str:
        """Return a formatted string of the current free spots."""
        if not self._free_counts:
            return "DisplayBoard: (no data)"
        lines = ["=== Parking Lot Display Board ==="]
        for level_num in sorted(self._free_counts):
            counts = self._free_counts[level_num]
            parts = [f"{size}: {count}" for size, count in sorted(counts.items())]
            lines.append(f"Level {level_num}: {', '.join(parts)}")
        lines.append("=================================")
        return "\n".join(lines)


class LogObserver:
    """Observer that logs park and leave events to console."""

    def on_vehicle_parked(self, vehicle: Vehicle, spot: ParkingSpot, ticket: Ticket) -> None:
        print(
            f"[LOG] Vehicle {vehicle.license_plate} ({vehicle.vehicle_type.value}) "
            f"parked at spot {spot.spot_id} (Level {spot.level}) "
            f"at {ticket.entry_time.strftime('%Y-%m-%d %H:%M:%S')}. Ticket: {ticket.ticket_id}"
        )

    def on_vehicle_left(self, vehicle: Vehicle, spot: ParkingSpot, ticket: Ticket, fee: float) -> None:
        exit_time = ticket.exit_time
        time_str = exit_time.strftime('%Y-%m-%d %H:%M:%S') if exit_time else "unknown"
        print(
            f"[LOG] Vehicle {vehicle.license_plate} left spot {spot.spot_id} "
            f"at {time_str}. Fee: ${fee:.2f}"
        )