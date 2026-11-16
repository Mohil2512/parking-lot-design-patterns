"""Pricing strategies for calculating parking fees."""

import math
from abc import ABC, abstractmethod
from datetime import datetime

from parking_lot.tickets import Ticket


class PricingStrategy(ABC):
    """Abstract strategy for calculating a parking fee."""

    @abstractmethod
    def calculate_fee(self, ticket: Ticket, exit_time: datetime) -> float:
        """Compute the parking fee for the given ticket and exit time."""


class HourlyPricing(PricingStrategy):
    """Charges a fixed rate per started hour (minimum 1 hour)."""

    def __init__(self, rate_per_hour: float = 5.0) -> None:
        if rate_per_hour < 0:
            raise ValueError("rate_per_hour must be non-negative.")
        self._rate_per_hour = rate_per_hour

    def calculate_fee(self, ticket: Ticket, exit_time: datetime) -> float:
        duration_seconds = (exit_time - ticket.entry_time).total_seconds()
        hours = max(1, math.ceil(duration_seconds / 3600))
        return round(hours * self._rate_per_hour, 2)


class FlatRatePricing(PricingStrategy):
    """Charges a single flat fee regardless of parking duration."""

    def __init__(self, flat_fee: float = 15.0) -> None:
        if flat_fee < 0:
            raise ValueError("flat_fee must be non-negative.")
        self._flat_fee = flat_fee

    def calculate_fee(self, ticket: Ticket, exit_time: datetime) -> float:
        return round(self._flat_fee, 2)


class WeekendPricing(PricingStrategy):
    """Charges a different hourly rate on weekends (Saturday/Sunday) vs weekdays."""

    def __init__(
        self,
        weekday_rate: float = 5.0,
        weekend_rate: float = 8.0,
    ) -> None:
        if weekday_rate < 0 or weekend_rate < 0:
            raise ValueError("Rates must be non-negative.")
        self._weekday_rate = weekday_rate
        self._weekend_rate = weekend_rate

    def calculate_fee(self, ticket: Ticket, exit_time: datetime) -> float:
        duration_seconds = (exit_time - ticket.entry_time).total_seconds()
        hours = max(1, math.ceil(duration_seconds / 3600))
        is_weekend = ticket.entry_time.weekday() >= 5
        rate = self._weekend_rate if is_weekend else self._weekday_rate
        return round(hours * rate, 2)

