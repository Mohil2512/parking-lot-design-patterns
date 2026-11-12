"""Custom exceptions for the parking lot system."""


class ParkingLotError(Exception):
    """Base exception for parking lot domain errors."""


class LotFullError(ParkingLotError):
    """Raised when no suitable free spot is available for a vehicle."""


class InvalidTicketError(ParkingLotError):
    """Raised when a ticket is unknown or has already been used to exit."""

