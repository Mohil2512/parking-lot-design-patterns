"""Core ParkingLot class coordinating levels, spots, tickets, and strategies."""

import uuid
from datetime import datetime
from collections.abc import Sequence

from parking_lot.allocation import FirstAvailable, SpotAllocationStrategy
from parking_lot.exceptions import InvalidTicketError, LotFullError
from parking_lot.levels import Level
from parking_lot.observers import Observer
from parking_lot.pricing import HourlyPricing, PricingStrategy
from parking_lot.spots import ParkingSpot
from parking_lot.tickets import Ticket
from parking_lot.vehicles import Vehicle


class ParkingLot:
    """Multi-level parking lot managing vehicle entry, exit, and fees."""

    def __init__(
        self,
        levels: list[Level],
        pricing_strategy: PricingStrategy | None = None,
        allocation_strategy: SpotAllocationStrategy | None = None,
        observers: Sequence[Observer] | None = None,
    ) -> None:
        if not levels:
            raise ValueError("ParkingLot must have at least one level.")
        self._levels = list(levels)
        self._pricing_strategy: PricingStrategy = pricing_strategy or HourlyPricing()
        self._allocation_strategy: SpotAllocationStrategy = (
            allocation_strategy or FirstAvailable()
        )
        self._active_tickets: dict[str, Ticket] = {}
        self._observers: list[Observer] = list(observers) if observers else []
        # Initialize observers with current lot state
        for observer in self._observers:
            if hasattr(observer, "update_from_lot"):
                observer.update_from_lot(self)

    @property
    def levels(self) -> tuple[Level, ...]:
        """Return an immutable view of the lot's levels."""
        return tuple(self._levels)

    @property
    def pricing_strategy(self) -> PricingStrategy:
        """Return the current pricing strategy."""
        return self._pricing_strategy

    @pricing_strategy.setter
    def pricing_strategy(self, strategy: PricingStrategy) -> None:
        """Swap the pricing strategy at runtime."""
        self._pricing_strategy = strategy

    @property
    def allocation_strategy(self) -> SpotAllocationStrategy:
        """Return the current spot allocation strategy."""
        return self._allocation_strategy

    @allocation_strategy.setter
    def allocation_strategy(self, strategy: SpotAllocationStrategy) -> None:
        """Swap the spot allocation strategy at runtime."""
        self._allocation_strategy = strategy

    def add_observer(self, observer: Observer) -> None:
        """Register an observer to receive park/leave events."""
        self._observers.append(observer)
        # Initialize observer with current lot state if it supports it (e.g., DisplayBoard)
        if hasattr(observer, "update_from_lot"):
            observer.update_from_lot(self)

    def _notify_parked(self, vehicle: Vehicle, spot: ParkingSpot, ticket: Ticket) -> None:
        for observer in self._observers:
            observer.on_vehicle_parked(vehicle, spot, ticket)

    def _notify_left(self, vehicle: Vehicle, spot: ParkingSpot, ticket: Ticket, fee: float) -> None:
        for observer in self._observers:
            observer.on_vehicle_left(vehicle, spot, ticket, fee)

    def park(self, vehicle: Vehicle, entry_time: datetime | None = None) -> Ticket:
        """Park a vehicle and return an active Ticket."""
        spot = self._allocation_strategy.allocate(self._levels, vehicle)
        if spot is None:
            raise LotFullError(
                f"No available spot for {vehicle.__class__.__name__} ({vehicle.license_plate})."
            )

        spot.assign(vehicle)
        ticket = Ticket(
            ticket_id=uuid.uuid4().hex[:8],
            vehicle=vehicle,
            spot=spot,
            entry_time=entry_time or datetime.now(),
        )
        self._active_tickets[ticket.ticket_id] = ticket
        self._notify_parked(vehicle, spot, ticket)
        return ticket

    def leave(self, ticket: Ticket, exit_time: datetime) -> float:
        """Process vehicle exit, free the spot, and return the parking fee."""
        active = self._active_tickets.get(ticket.ticket_id)
        if active is None or active is not ticket or ticket.exit_time is not None:
            raise InvalidTicketError(f"Ticket {ticket.ticket_id!r} is invalid or already closed.")

        if exit_time < ticket.entry_time:
            raise ValueError("exit_time cannot be earlier than entry_time.")

        fee = self._pricing_strategy.calculate_fee(ticket, exit_time)

        ticket.exit_time = exit_time
        ticket.spot.release()
        del self._active_tickets[ticket.ticket_id]
        self._notify_left(ticket.vehicle, ticket.spot, ticket, fee)
        return fee
