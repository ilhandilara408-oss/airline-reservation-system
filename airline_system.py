"""
Airline Management and Reservation System (Console-Based)
========================================================
This module provides a clean, modular, and submission-ready implementation of an
Airline Management and Reservation System using Object-Oriented Programming (OOP)
and SOLID design principles.

SOLID Principles Applied (Academic Summary)
------------------------------------------
- Single Responsibility Principle (SRP):
  Each class has one clear responsibility (e.g., `Flight` manages seat state,
  `Reservation` manages reservation lifecycle, `Logger` handles logging).

- Open/Closed Principle (OCP):
  The system is open for extension but closed for modification. New payment or
  notification types can be added by introducing new subclasses of the existing
  abstractions without changing `Reservation`.

- Liskov Substitution Principle (LSP):
  Any subclass of `PaymentMethod` or `NotificationService` can replace the base
  abstraction without breaking correctness (they honor the same contracts).

- Interface Segregation Principle (ISP):
  Small, focused interfaces are used (`process_payment`, `send`) so implementers
  are not forced to depend on methods they do not use.

- Dependency Inversion Principle (DIP):
  High-level policy (`Reservation.confirm/cancel`) depends on abstractions
  (`PaymentMethod`, `NotificationService`) rather than concrete implementations.

OOP Concepts Used (Where They Appear)
------------------------------------
- Abstraction:
  `PaymentMethod` and `NotificationService` are abstract base classes (ABC) that
  define stable contracts for payment processing and notifications.

- Inheritance:
  `Passenger` inherits from `Person`; concrete payment/notification classes
  inherit from their ABCs.

- Composition:
  A `Reservation` contains exactly one `Passenger` and one `Flight` object.

- Dependency Injection:
  `Logger`, `NotificationService`, and the per-reservation `PaymentMethod` are
  supplied from outside (injected), not created inside core domain classes.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date, datetime
from typing import Dict, Iterable, List, Optional
from uuid import uuid4


# ----------------------------
# Logger (simple console logger)
# ----------------------------
class Logger:
    """
    Logger is injected (Dependency Injection) into services/entities that need it.
    Keeping it small and focused supports Single Responsibility.
    """

    def info(self, message: str) -> None:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[INFO] {timestamp} - {message}")

    def warning(self, message: str) -> None:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[WARN] {timestamp} - {message}")

    def error(self, message: str) -> None:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[ERROR] {timestamp} - {message}")


# ----------------------------
# People
# ----------------------------
@dataclass(frozen=True)
class Person:
    """
    Base class for people in the system.
    (Inheritance is used by Passenger -> Person)
    """

    full_name: str


@dataclass(frozen=True)
class Passenger(Person):
    """
    Passenger inherits from Person (Inheritance).
    """

    passenger_id: str
    email: str
    phone: str


# ----------------------------
# Flight
# ----------------------------
class Flight:
    """
    Flight is a domain entity holding flight details and seat availability.
    """

    TOTAL_SEATS = 150  # Business rule: each flight has 150 seats

    def __init__(
        self,
        flight_no: str,
        flight_date: date,
        departure_airport: str,
        arrival_airport: str,
        departure_time: str,
        arrival_time: str,
        base_fare: float,
    ) -> None:
        self.flight_no = flight_no
        self.flight_date = flight_date
        self.departure_airport = departure_airport
        self.arrival_airport = arrival_airport
        self.departure_time = departure_time
        self.arrival_time = arrival_time
        self.base_fare = float(base_fare)

        self._available_seats = Flight.TOTAL_SEATS

    @property
    def available_seats(self) -> int:
        return self._available_seats

    def has_available_seats(self, requested: int = 1) -> bool:
        return self._available_seats >= requested

    def reserve_seat(self, count: int = 1) -> None:
        if count <= 0:
            raise ValueError("Seat count must be positive.")
        if not self.has_available_seats(count):
            raise ValueError("Not enough available seats.")
        self._available_seats -= count

    def release_seat(self, count: int = 1) -> None:
        if count <= 0:
            raise ValueError("Seat count must be positive.")
        self._available_seats += count
        if self._available_seats > Flight.TOTAL_SEATS:
            self._available_seats = Flight.TOTAL_SEATS

    def details(self) -> str:
        return (
            f"Flight {self.flight_no} | {self.flight_date.isoformat()} | "
            f"{self.departure_airport} -> {self.arrival_airport} | "
            f"Dep: {self.departure_time} Arr: {self.arrival_time} | "
            f"Seats: {self.available_seats}/{Flight.TOTAL_SEATS} | "
            f"Fare: {self.base_fare:.2f}"
        )


# ----------------------------
# Payment Abstraction (ABC) + Implementations
# ----------------------------
class PaymentMethod(ABC):
    """
    Abstraction via ABC:
    - Reservation depends on this abstraction, not concrete payment types (DIP).
    """

    @abstractmethod
    def process_payment(self, amount: float) -> bool:
        """Return True if payment succeeds; False if it fails."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Display name of the payment method."""


class CashPayment(PaymentMethod):
    @property
    def name(self) -> str:
        return "Cash"

    def process_payment(self, amount: float) -> bool:
        # In real life, cash is confirmed at counter; here we assume success.
        return amount > 0


class CreditCardPayment(PaymentMethod):
    def __init__(self, card_number_last4: str, card_holder: str) -> None:
        self._last4 = card_number_last4.strip()
        self._holder = card_holder.strip()

    @property
    def name(self) -> str:
        return "Credit Card"

    def process_payment(self, amount: float) -> bool:
        # Lightweight "realistic" validation. For demo, provide valid inputs.
        if amount <= 0:
            return False
        if len(self._last4) != 4 or not self._last4.isdigit():
            return False
        if not self._holder:
            return False
        return True


class BankTransferPayment(PaymentMethod):
    def __init__(self, iban: str, account_name: str) -> None:
        self._iban = iban.replace(" ", "").upper()
        self._account_name = account_name.strip()

    @property
    def name(self) -> str:
        return "Bank Transfer"

    def process_payment(self, amount: float) -> bool:
        if amount <= 0:
            return False
        if not self._account_name:
            return False
        # Simple IBAN sanity check (not full validation)
        if len(self._iban) < 10 or not self._iban[:2].isalpha():
            return False
        return True


# ----------------------------
# Notification Abstraction (ABC) + Implementations
# ----------------------------
class NotificationService(ABC):
    """
    Abstraction via ABC:
    - Reservation depends on this abstraction, not concrete email/sms (DIP).
    """

    @abstractmethod
    def send(self, recipient: Passenger, message: str) -> None:
        """Send a notification message to a passenger."""

    @property
    @abstractmethod
    def channel(self) -> str:
        """Channel display name."""


class EmailNotification(NotificationService):
    @property
    def channel(self) -> str:
        return "Email"

    def send(self, recipient: Passenger, message: str) -> None:
        print(f"[NOTIFY:{self.channel}] To: {recipient.email} | {message}")


class SMSNotification(NotificationService):
    @property
    def channel(self) -> str:
        return "SMS"

    def send(self, recipient: Passenger, message: str) -> None:
        print(f"[NOTIFY:{self.channel}] To: {recipient.phone} | {message}")


class NotificationHub(NotificationService):
    """
    Composite notification service (Composition):
    - Lets the system remain Open/Closed: add new channels without changing Reservation.
    """

    def __init__(self, services: Iterable[NotificationService]) -> None:
        self._services = list(services)

    @property
    def channel(self) -> str:
        return "Multi-Channel"

    def send(self, recipient: Passenger, message: str) -> None:
        for service in self._services:
            service.send(recipient, message)


# ----------------------------
# Reservation (Composition + Lifecycle)
# ----------------------------
class Reservation:
    """
    Reservation contains (Composition) exactly:
    - ONE Passenger
    - ONE Flight

    It also receives dependencies (Dependency Injection):
    - payment_method (PaymentMethod abstraction)
    - notifier (NotificationService abstraction)
    - logger (Logger)
    """

    def __init__(
        self,
        passenger: Passenger,
        flight: Flight,
        payment_method: PaymentMethod,
        notifier: NotificationService,
        logger: Logger,
    ) -> None:
        self.reservation_id = str(uuid4())
        # Business rule: A reservation must contain exactly ONE passenger and ONE flight.
        # (Composition) Reservation owns these domain objects for its lifecycle.
        self.passenger = passenger
        self.flight = flight

        # (Dependency Injection) These collaborators are injected from outside.
        # Reservation depends on abstractions (DIP), not concrete implementations.
        self._payment_method = payment_method
        self._notifier = notifier
        self._logger = logger

        self._confirmed = False
        self._cancelled = False

    @property
    def is_confirmed(self) -> bool:
        return self._confirmed

    @property
    def is_cancelled(self) -> bool:
        return self._cancelled

    def confirm(self) -> bool:
        """
        confirm() behavior (as required):
        - checks seat availability
        - processes payment
        - updates seat count
        - sends notification
        - logs action
        """

        if self._cancelled:
            self._logger.warning(
                f"Reservation {self.reservation_id} cannot be confirmed because it is cancelled."
            )
            return False
        if self._confirmed:
            # Prevent duplicate confirmations (idempotency): calling confirm() again
            # should not charge again or decrement seats twice.
            self._logger.warning(f"Reservation {self.reservation_id} is already confirmed.")
            return True

        # 1) seat availability
        if not self.flight.has_available_seats(1):
            self._logger.warning(
                f"Reservation {self.reservation_id} failed: no seats available on flight {self.flight.flight_no}."
            )
            return False

        # 2) payment
        amount = self.flight.base_fare
        # (Abstraction) Reservation uses the PaymentMethod interface, not a concrete payment class.
        payment_ok = self._payment_method.process_payment(amount)
        if not payment_ok:
            self._logger.warning(
                f"Reservation {self.reservation_id} failed: payment failed via {self._payment_method.name}."
            )
            return False

        # 3) update seats
        self.flight.reserve_seat(1)
        self._confirmed = True

        # 4) notify + 5) log
        message = (
            f"Reservation CONFIRMED ({self.reservation_id}). "
            f"Passenger: {self.passenger.full_name}. "
            f"Flight: {self.flight.flight_no} on {self.flight.flight_date.isoformat()}. "
            f"Payment: {self._payment_method.name}. "
            f"Remaining seats: {self.flight.available_seats}."
        )
        # (Abstraction) Reservation sends notifications via NotificationService.
        self._notifier.send(self.passenger, message)
        self._logger.info(message)
        return True

    def cancel(self) -> bool:
        """
        cancel() behavior (as required):
        - updates seat count
        - sends notification
        - logs action
        """

        if self._cancelled:
            self._logger.warning(f"Reservation {self.reservation_id} is already cancelled.")
            return True

        # Only confirmed reservations should release a seat
        if self._confirmed:
            self.flight.release_seat(1)

        self._cancelled = True
        self._confirmed = False

        message = (
            f"Reservation CANCELLED ({self.reservation_id}). "
            f"Passenger: {self.passenger.full_name}. "
            f"Flight: {self.flight.flight_no}. "
            f"Seats now available: {self.flight.available_seats}."
        )
        self._notifier.send(self.passenger, message)
        self._logger.info(message)
        return True

    def summary(self) -> str:
        status = "CONFIRMED" if self._confirmed else "CANCELLED" if self._cancelled else "PENDING"
        return (
            f"Reservation {self.reservation_id} | {status} | "
            f"{self.passenger.full_name} | Flight {self.flight.flight_no}"
        )


# ----------------------------
# AirlineManagementSystem (search, create/cancel, view)
# ----------------------------
class AirlineManagementSystem:
    """
    High-level orchestrator (application/service layer).
    Keeps flight searching and reservation tracking in one place.

    Dependencies (DI):
    - logger injected (not created inside)
    - notification service injected and passed down

    Payment method remains a per-reservation injected dependency (varies by booking).
    """

    def __init__(self, flights: List[Flight], notifier: NotificationService, logger: Logger) -> None:
        self._flights = flights
        self._notifier = notifier
        self._logger = logger
        self._reservations: Dict[str, Reservation] = {}

    def search_flights(self, flight_date: date, departure: str, arrival: str) -> List[Flight]:
        departure = departure.strip().upper()
        arrival = arrival.strip().upper()

        matches = [
            f
            for f in self._flights
            if f.flight_date == flight_date
            and f.departure_airport.upper() == departure
            and f.arrival_airport.upper() == arrival
        ]

        self._logger.info(
            f"Searched flights: date={flight_date.isoformat()} from={departure} to={arrival} -> {len(matches)} found."
        )
        return matches

    def view_flight_details(self, flight_no: str) -> Optional[str]:
        flight_no = flight_no.strip().upper()
        flight = next((f for f in self._flights if f.flight_no.upper() == flight_no), None)
        if not flight:
            self._logger.warning(f"Flight not found: {flight_no}")
            return None
        self._logger.info(f"Viewed flight details: {flight_no}")
        return flight.details()

    def create_reservation(
        self,
        passenger: Passenger,
        flight: Flight,
        payment_method: PaymentMethod,
    ) -> Reservation:
        """
        Creates a reservation object (Composition) but does not auto-confirm.
        Payment method is injected (DI) per reservation.
        """
        reservation = Reservation(
            passenger=passenger,
            flight=flight,
            payment_method=payment_method,
            notifier=self._notifier,
            logger=self._logger,
        )
        self._reservations[reservation.reservation_id] = reservation
        self._logger.info(
            f"Created reservation {reservation.reservation_id} (PENDING) for {passenger.full_name} on flight {flight.flight_no}."
        )
        return reservation

    def get_reservation(self, reservation_id: str) -> Optional[Reservation]:
        return self._reservations.get(reservation_id)

    def cancel_reservation(self, reservation_id: str) -> bool:
        reservation = self.get_reservation(reservation_id)
        if not reservation:
            self._logger.warning(f"Cancel failed: reservation not found: {reservation_id}")
            return False
        return reservation.cancel()

    def list_reservations(self) -> List[str]:
        return [r.summary() for r in self._reservations.values()]


# ----------------------------
# Demo Scenario (as required)
# ----------------------------
def _seed_flights() -> List[Flight]:
    d = date(2026, 4, 8)
    return [
        Flight(
            flight_no="TK101",
            flight_date=d,
            departure_airport="IST",
            arrival_airport="ESB",
            departure_time="10:00",
            arrival_time="11:10",
            base_fare=1500.0,
        ),
        Flight(
            flight_no="TK202",
            flight_date=d,
            departure_airport="IST",
            arrival_airport="ADB",
            departure_time="12:30",
            arrival_time="13:45",
            base_fare=1700.0,
        ),
    ]


def main() -> None:
    print("=== AIRLINE RESERVATION SYSTEM DEMO ===")
    logger = Logger()

    # Notification channels (Email + SMS) via a composite hub (Open/Closed)
    notifier = NotificationHub([EmailNotification(), SMSNotification()])

    system = AirlineManagementSystem(flights=_seed_flights(), notifier=notifier, logger=logger)

    # Search and view details
    target_date = date(2026, 4, 8)
    flights = system.search_flights(target_date, "IST", "ESB")
    if not flights:
        logger.error("No flights found for the demo. Exiting.")
        return

    flight = flights[0]
    details = system.view_flight_details(flight.flight_no)
    if details:
        print(details)

    # Passengers
    p1 = Passenger(full_name="Dilara Ilhan", passenger_id="P001", email="dilara@example.com", phone="+90-500-000-0001")
    p2 = Passenger(full_name="Ilhan Kaya", passenger_id="P002", email="ilhan@example.com", phone="+90-500-000-0002")
    p3 = Passenger(full_name="Ayse Demir", passenger_id="P003", email="ayse@example.com", phone="+90-500-000-0003")

    # 1) Reservation with Credit Card
    r1 = system.create_reservation(
        passenger=p1,
        flight=flight,
        payment_method=CreditCardPayment(card_number_last4="4242", card_holder=p1.full_name),
    )
    r1.confirm()

    # 2) Reservation with Bank Transfer
    r2 = system.create_reservation(
        passenger=p2,
        flight=flight,
        payment_method=BankTransferPayment(iban="TR12 3456 7890 1234 5678 9012 34", account_name=p2.full_name),
    )
    r2.confirm()

    # 3) Reservation with Cash
    r3 = system.create_reservation(
        passenger=p3,
        flight=flight,
        payment_method=CashPayment(),
    )
    r3.confirm()

    # 4) Cancel one reservation
    system.cancel_reservation(r2.reservation_id)

    print("\n--- Reservations ---")
    for line in system.list_reservations():
        print(line)

    print("\n--- Final Flight Details ---")
    print(system.view_flight_details(flight.flight_no) or "(not found)")


if __name__ == "__main__":
    main()

