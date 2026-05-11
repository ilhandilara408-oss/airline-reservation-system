# Airline Reservation System (Python)

## Overview

The system models a small airline domain: flights, passengers, reservations, payments, and notifications. It demonstrates clean architecture through abstractions (`PaymentMethod`, `NotificationService`) that can be extended without modifying core logic.

## SOLID Principles Applied

- **Single Responsibility (SRP)** — Each class has one clear job (`Flight` manages seats, `Reservation` manages reservation lifecycle, `Logger` handles logging).
- **Open/Closed (OCP)** — New payment or notification types can be added by creating new subclasses without changing `Reservation`.
- **Liskov Substitution (LSP)** — Any subclass of `PaymentMethod` or `NotificationService` can replace the base abstraction without breaking correctness.
- **Interface Segregation (ISP)** — Small, focused interfaces (`process_payment`, `send`) so implementers aren't forced to depend on methods they don't use.
- **Dependency Inversion (DIP)** — High-level policy (`Reservation.confirm/cancel`) depends on abstractions, not concrete classes.

## OOP Concepts Used

- **Abstraction** — `PaymentMethod` and `NotificationService` are abstract base classes (ABC)
- **Inheritance** — `Passenger` inherits from `Person`; concrete payment/notification classes inherit from their ABCs
- **Composition** — A `Reservation` contains exactly one `Passenger` and one `Flight`
- **Dependency Injection** — `Logger`, `NotificationService`, and `PaymentMethod` are injected from outside

## Main Classes

| Class | Responsibility |
|-------|----------------|
| `Logger` | Console logging (info / warning / error) |
| `Person` / `Passenger` | Person and passenger models |
| `Flight` | Flight details and seat state management |
| `PaymentMethod` (ABC) | Payment contract |
| `CashPayment`, `CreditCardPayment`, `BankTransferPayment` | Concrete payment implementations |
| `NotificationService` (ABC) | Notification contract |
| `EmailNotification`, `SMSNotification`, `NotificationHub` | Concrete notification channels |
| `Reservation` | Reservation lifecycle (confirm / cancel) |
| `AirlineManagementSystem` | Top-level orchestrator: search flights, create / cancel reservations |

## Requirements

- Python 3.8+
- No external dependencies (uses only the standard library)

## Run

```bash
python airline_system.py
```

The `main()` function runs a demo: searches a flight, creates three reservations using different payment methods (credit card, bank transfer, cash), then cancels one and prints the final state.

## Files

- `airline_system.py` — Full source code
