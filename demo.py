#!/usr/bin/env python
"""Demo script for the parking lot system.

This script demonstrates:
- Building a 2-level parking lot with different spot types
- Parking various vehicles (motorcycle, car, truck)
- Showing the display board
- Vehicles leaving with fee calculation
- Swapping pricing strategies at runtime
"""

from datetime import datetime, timedelta

from parking_lot import (
    ParkingLot,
    Level,
    MotorcycleSpot,
    CarSpot,
    LargeSpot,
    VehicleFactory,
    HourlyPricing,
    FlatRatePricing,
    WeekendPricing,
    FirstAvailable,
    NearestToEntrance,
    DisplayBoard,
    LogObserver,
)


def build_demo_lot() -> ParkingLot:
    """Create a 2-level parking lot with mixed spot types and distances."""
    # Level 1: 2 motorcycle spots, 2 car spots
    level1 = Level(
        1,
        [
            MotorcycleSpot("1-M1", level=1, distance_from_entrance=5),
            MotorcycleSpot("1-M2", level=1, distance_from_entrance=10),
            CarSpot("1-C1", level=1, distance_from_entrance=15),
            CarSpot("1-C2", level=1, distance_from_entrance=20),
        ],
    )

    # Level 2: 1 large spot (for trucks), 1 car spot
    level2 = Level(
        2,
        [
            LargeSpot("2-L1", level=2, distance_from_entrance=25),
            CarSpot("2-C1", level=2, distance_from_entrance=30),
        ],
    )

    # Create lot with hourly pricing, first-available allocation, and observers
    board = DisplayBoard()
    logger = LogObserver()

    lot = ParkingLot(
        levels=[level1, level2],
        pricing_strategy=HourlyPricing(rate_per_hour=5.0),
        allocation_strategy=FirstAvailable(),
        observers=[board, logger],
    )

    return lot, board


def run_demo() -> None:
    """Run the parking lot demonstration."""
    print("=" * 60)
    print("PARKING LOT DEMO")
    print("=" * 60)

    lot, board = build_demo_lot()

    # Fixed entry time for deterministic demo
    base_time = datetime(2026, 6, 15, 9, 0, 0)  # Monday

    print("\n--- Initial Display Board ---")
    print(board.show())

    # Park a motorcycle
    print("\n--- Parking Motorcycle MOTO-001 ---")
    moto_ticket = lot.park(VehicleFactory.create("motorcycle", "MOTO-001"), entry_time=base_time)
    print(f"Ticket: {moto_ticket.ticket_id}, Spot: {moto_ticket.spot.spot_id}")

    # Park a car
    print("\n--- Parking Car CAR-001 ---")
    car_ticket = lot.park(VehicleFactory.create("car", "CAR-001"), entry_time=base_time + timedelta(minutes=10))
    print(f"Ticket: {car_ticket.ticket_id}, Spot: {car_ticket.spot.spot_id}")

    # Park a truck (needs large spot)
    print("\n--- Parking Truck TRUCK-001 ---")
    truck_ticket = lot.park(VehicleFactory.create("truck", "TRUCK-001"), entry_time=base_time + timedelta(minutes=20))
    print(f"Ticket: {truck_ticket.ticket_id}, Spot: {truck_ticket.spot.spot_id}")

    print("\n--- Display Board After Parking ---")
    print(board.show())

    # Motorcycle leaves after 1 hour
    print("\n--- Motorcycle MOTO-001 Leaves (1 hour) ---")
    moto_fee = lot.leave(moto_ticket, exit_time=base_time + timedelta(hours=1))
    print(f"Fee: ${moto_fee:.2f}")

    # Car leaves after 2.5 hours
    print("\n--- Car CAR-001 Leaves (2.5 hours) ---")
    car_fee = lot.leave(car_ticket, exit_time=base_time + timedelta(hours=2, minutes=30))
    print(f"Fee: ${car_fee:.2f}")

    print("\n--- Display Board After Two Exits ---")
    print(board.show())

    # Demonstrate strategy swap: change to FlatRatePricing
    print("\n" + "=" * 60)
    print("STRATEGY SWAP DEMO: Switching to FlatRatePricing ($15 flat fee)")
    print("=" * 60)

    lot.pricing_strategy = FlatRatePricing(flat_fee=15.0)

    # Park another car with flat rate
    print("\n--- Parking Car CAR-002 (Flat Rate) ---")
    car2_ticket = lot.park(VehicleFactory.create("car", "CAR-002"), entry_time=base_time + timedelta(hours=3))
    print(f"Ticket: {car2_ticket.ticket_id}, Spot: {car2_ticket.spot.spot_id}")

    # Leave after 5 hours - still $15
    print("\n--- Car CAR-002 Leaves (5 hours later) ---")
    car2_fee = lot.leave(car2_ticket, exit_time=base_time + timedelta(hours=8))
    print(f"Fee: ${car2_fee:.2f} (flat rate, regardless of duration)")

    # Demonstrate allocation strategy swap
    print("\n" + "=" * 60)
    print("ALLOCATION STRATEGY SWAP: Switching to NearestToEntrance")
    print("=" * 60)

    lot.allocation_strategy = NearestToEntrance()

    # Park a motorcycle - should get nearest spot
    print("\n--- Parking Motorcycle MOTO-002 (NearestToEntrance) ---")
    moto2_ticket = lot.park(VehicleFactory.create("motorcycle", "MOTO-002"), entry_time=base_time + timedelta(hours=9))
    print(f"Ticket: {moto2_ticket.ticket_id}, Spot: {moto2_ticket.spot.spot_id} (distance: {moto2_ticket.spot.distance_from_entrance})")

    print("\n--- Final Display Board ---")
    print(board.show())

    print("\n" + "=" * 60)
    print("DEMO COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    run_demo()