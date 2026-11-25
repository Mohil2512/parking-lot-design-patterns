# Parking Lot Design Patterns

A multi-level parking lot system implemented in Python demonstrating clean object-oriented design and classic design patterns.

## Overview

This project implements a parking lot system with:
- Multiple levels, each with spots of different sizes (motorcycle, car, large)
- Vehicles (motorcycle, car, truck) that park in suitable spots
- Ticket-based entry/exit with fee calculation
- Real-time display board showing free spots per level
- Pluggable pricing and spot allocation strategies

## Design Patterns Used

| Pattern | Location | Why It's Used |
|---------|----------|---------------|
| **Factory** | `VehicleFactory` in `vehicles.py` | Creates the right `Vehicle` subclass from a type string. New vehicle types can be registered without modifying existing code (Open/Closed Principle). |
| **Strategy (Pricing)** | `PricingStrategy` + `HourlyPricing`, `FlatRatePricing`, `WeekendPricing` in `pricing.py` | The lot can swap fee calculation algorithms at runtime without changing `ParkingLot` code. |
| **Strategy (Allocation)** | `SpotAllocationStrategy` + `FirstAvailable`, `NearestToEntrance` in `allocation.py` | The spot selection algorithm is replaceable (e.g., first-fit vs. nearest-to-entrance) without modifying the lot. |
| **Observer** | `Observer` + `DisplayBoard`, `LogObserver` in `observers.py` | Observers are notified on every park/leave event. The display board updates automatically; the log observer prints audit trails. |
| **Dependency Injection** | `ParkingLot.__init__` in `lot.py` | Strategies and observers are passed in, not hardcoded. No Singleton needed. |

## Class Diagram

```mermaid
classDiagram
    %% Vehicle hierarchy
    class Vehicle {
        <<abstract>>
        +license_plate: str
        +vehicle_type: VehicleType
    }
    class Motorcycle
    class Car
    class Truck
    class VehicleFactory {
        +create(type: str, plate: str) Vehicle
        +register(type: str, cls: type)
    }
    class VehicleType {
        <<enumeration>>
        MOTORCYCLE
        CAR
        TRUCK
    }
    Vehicle <|-- Motorcycle
    Vehicle <|-- Car
    Vehicle <|-- Truck
    VehicleFactory ..> Vehicle : creates
    Vehicle ..> VehicleType : uses

    %% Spot hierarchy
    class ParkingSpot {
        <<abstract>>
        +spot_id: str
        +level: int
        +distance_from_entrance: int
        +is_free: bool
        +can_fit(vehicle): bool
        +assign(vehicle)
        +release() Vehicle
    }
    class MotorcycleSpot
    class CarSpot
    class LargeSpot
    class SpotSize {
        <<enumeration>>
        MOTORCYCLE
        CAR
        LARGE
    }
    ParkingSpot <|-- MotorcycleSpot
    ParkingSpot <|-- CarSpot
    ParkingSpot <|-- LargeSpot
    ParkingSpot ..> SpotSize : uses
    ParkingSpot ..> Vehicle : fits

    %% Level
    class Level {
        +level_number: int
        +spots: list~ParkingSpot~
        +add_spot(spot)
        +free_spots() list~ParkingSpot~
        +find_free_spot(vehicle) ParkingSpot
        +free_spot_counts() dict~SpotSize, int~
    }
    Level o-- ParkingSpot : contains

    %% Ticket
    class Ticket {
        +ticket_id: str
        +vehicle: Vehicle
        +spot: ParkingSpot
        +entry_time: datetime
        +exit_time: datetime?
    }
    Ticket ..> Vehicle
    Ticket ..> ParkingSpot

    %% Pricing Strategy
    class PricingStrategy {
        <<abstract>>
        +calculate_fee(ticket, exit_time) float
    }
    class HourlyPricing
    class FlatRatePricing
    class WeekendPricing
    PricingStrategy <|-- HourlyPricing
    PricingStrategy <|-- FlatRatePricing
    PricingStrategy <|-- WeekendPricing

    %% Allocation Strategy
    class SpotAllocationStrategy {
        <<abstract>>
        +allocate(levels, vehicle) ParkingSpot?
    }
    class FirstAvailable
    class NearestToEntrance
    SpotAllocationStrategy <|-- FirstAvailable
    SpotAllocationStrategy <|-- NearestToEntrance

    %% Observer
    class Observer {
        <<abstract>>
        +on_vehicle_parked(vehicle, spot, ticket)
        +on_vehicle_left(vehicle, spot, ticket, fee)
    }
    class DisplayBoard
    class LogObserver
    Observer <|-- DisplayBoard
    Observer <|-- LogObserver

    %% ParkingLot (central coordinator)
    class ParkingLot {
        +levels: list~Level~
        +pricing_strategy: PricingStrategy
        +allocation_strategy: SpotAllocationStrategy
        +observers: list~Observer~
        +park(vehicle, entry_time) Ticket
        +leave(ticket, exit_time) float
        +add_observer(observer)
    }
    ParkingLot o-- Level
    ParkingLot --> PricingStrategy : uses
    ParkingLot --> SpotAllocationStrategy : uses
    ParkingLot --> Observer : notifies
    ParkingLot ..> Ticket : creates

    %% Exceptions
    class ParkingLotError
    class LotFullError
    class InvalidTicketError
    ParkingLotError <|-- LotFullError
    ParkingLotError <|-- InvalidTicketError
```

## Project Structure

```
parking-lot-design-patterns/
├── parking_lot/
│   ├── __init__.py          # Public exports
│   ├── vehicles.py          # Vehicle hierarchy + VehicleFactory
│   ├── spots.py             # ParkingSpot hierarchy + fitting rules
│   ├── levels.py            # Level management
│   ├── tickets.py           # Ticket dataclass
│   ├── pricing.py           # PricingStrategy implementations
│   ├── allocation.py        # SpotAllocationStrategy implementations
│   ├── observers.py         # Observer pattern (DisplayBoard, LogObserver)
│   ├── lot.py               # ParkingLot coordinator
│   └── exceptions.py        # Custom exceptions
├── tests/
│   ├── test_vehicles.py
│   ├── test_spots_and_levels.py
│   ├── test_pricing.py
│   ├── test_lot.py
│   ├── test_allocation.py
│   └── test_observers.py
├── demo.py                  # Runnable demonstration
├── requirements.txt         # pytest only
├── .github/workflows/ci.yml # GitHub Actions CI
└── README.md
```

## Running the Demo

```bash
# Install dependencies
pip install -r requirements.txt

# Run the demo
python demo.py
```

### Example Output

```
============================================================
PARKING LOT DEMO
============================================================

--- Initial Display Board ---
=== Parking Lot Display Board ===
Level 1: car: 2, large: 0, motorcycle: 2
Level 2: car: 1, large: 1, motorcycle: 0
=================================

--- Parking Motorcycle MOTO-001 ---
[LOG] Vehicle MOTO-001 (motorcycle) parked at spot 1-M1 (Level 1) at 2026-06-15 09:00:00. Ticket: 206ad743
Ticket: 206ad743, Spot: 1-M1

--- Parking Car CAR-001 ---
[LOG] Vehicle CAR-001 (car) parked at spot 1-C1 (Level 1) at 2026-06-15 09:10:00. Ticket: 63556b39
Ticket: 63556b39, Spot: 1-C1

--- Parking Truck TRUCK-001 ---
[LOG] Vehicle TRUCK-001 (truck) parked at spot 2-L1 (Level 2) at 2026-06-15 09:20:00. Ticket: a81982d5
Ticket: a81982d5, Spot: 2-L1

--- Display Board After Parking ---
=== Parking Lot Display Board ===
Level 1: car: 1, large: 0, motorcycle: 1
Level 2: car: 1, large: 0, motorcycle: 0
=================================

--- Motorcycle MOTO-001 Leaves (1 hour) ---
[LOG] Vehicle MOTO-001 left spot 1-M1 at 2026-06-15 10:00:00. Fee: $5.00
Fee: $5.00

--- Car CAR-001 Leaves (2.5 hours) ---
[LOG] Vehicle CAR-001 left spot 1-C1 at 2026-06-15 11:30:00. Fee: $15.00
Fee: $15.00

--- Display Board After Two Exits ---
=== Parking Lot Display Board ===
Level 1: car: 2, large: 0, motorcycle: 2
Level 2: car: 1, large: 0, motorcycle: 0
=================================

============================================================
STRATEGY SWAP DEMO: Switching to FlatRatePricing ($15 flat fee)
============================================================

--- Parking Car CAR-002 (Flat Rate) ---
[LOG] Vehicle CAR-002 (car) parked at spot 1-C1 (Level 1) at 2026-06-15 12:00:00. Ticket: a28149f9
Ticket: a28149f9, Spot: 1-C1

--- Car CAR-002 Leaves (5 hours later) ---
[LOG] Vehicle CAR-002 left spot 1-C1 at 2026-06-15 17:00:00. Fee: $15.00
Fee: $15.00 (flat rate, regardless of duration)

============================================================
ALLOCATION STRATEGY SWAP: Switching to NearestToEntrance
============================================================

--- Parking Motorcycle MOTO-002 (NearestToEntrance) ---
[LOG] Vehicle MOTO-002 (motorcycle) parked at spot 1-M1 (Level 1) at 2026-06-15 18:00:00. Ticket: 8edb2b0a
Ticket: 8edb2b0a, Spot: 1-M1 (distance: 5)

--- Final Display Board ---
=== Parking Lot Display Board ===
Level 1: car: 2, large: 0, motorcycle: 1
Level 2: car: 1, large: 0, motorcycle: 0
=================================

============================================================
DEMO COMPLETE
============================================================
```

## Running Tests

```bash
# Run all tests
python -m pytest -v

# Run with coverage
pip install pytest-cov
python -m pytest --cov=parking_lot -v
```

## Key Design Decisions

1. **No Singleton**: `ParkingLot` is a plain class instantiated with dependencies injected via constructor. This makes testing easy and avoids global state.

2. **Abstract Base Classes**: `Vehicle`, `ParkingSpot`, `PricingStrategy`, `SpotAllocationStrategy`, and `Observer` are ABCs, ensuring subclasses implement required methods.

3. **Open/Closed Principle**: New vehicle types, pricing strategies, allocation strategies, or observers can be added without modifying existing code.

4. **Dependency Inversion**: `ParkingLot` depends on abstractions (`PricingStrategy`, `SpotAllocationStrategy`, `Observer`), not concrete implementations.

5. **Deterministic Testing**: `park()` and `leave()` accept explicit `entry_time` and `exit_time` parameters, so tests don't rely on `datetime.now()`.

6. **Encapsulation**: Internal state (`_active_tickets`, `_observers`, etc.) is private; access is via properties and methods.

## Extending the System

### Add a New Vehicle Type
```python
from parking_lot.vehicles import Vehicle, VehicleFactory, VehicleType

class Bus(Vehicle):
    @property
    def vehicle_type(self) -> VehicleType:
        return VehicleType("bus")  # or extend VehicleType enum

VehicleFactory.register("bus", Bus)
# Now VehicleFactory.create("bus", "PLATE-1") works
```

### Add a New Pricing Strategy
```python
from parking_lot.pricing import PricingStrategy
from parking_lot.tickets import Ticket
from datetime import datetime

class DynamicPricing(PricingStrategy):
    def calculate_fee(self, ticket: Ticket, exit_time: datetime) -> float:
        # Your custom logic
        return 42.0

lot.pricing_strategy = DynamicPricing()
```

## License

MIT