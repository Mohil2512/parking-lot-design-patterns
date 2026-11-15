"""Parking ticket model."""

from dataclasses import dataclass
from datetime import datetime

from parking_lot.spots import ParkingSpot
from parking_lot.vehicles import Vehicle


@dataclass
class Ticket:
    """Represents a parking session from entry to exit."""

    ticket_id: str
    vehicle: Vehicle
    spot: ParkingSpot
    entry_time: datetime
    exit_time: datetime | None = None

