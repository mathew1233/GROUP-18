# Clinic Appointment & Billing System: Design Notes

## Assumptions
- Money is whole Ugandan shillings (UGX), stored as `int` to avoid floating-point errors.
- Phones follow the Ugandan mobile format (`07XXXXXXXX` or `+2567XXXXXXXX`).
- Completing an appointment automatically issues a bill for the doctor's consultation fee.
- A doctor cannot be booked twice at the same time (unless the earlier booking was cancelled).

## UML class diagram (Mermaid: paste into https://mermaid.live to export an image)

```mermaid
classDiagram
    class Person {
        <<abstract>>
        -str _name
        -str _phone
        +introduce()* str
    }
    class Patient {
        -str _patient_id
        -list _appointments
        -list _bills
        +outstanding_balance() int
    }
    class Staff {
        <<abstract>>
        -str _staff_id
        -int _base_salary
        +calculate_pay()* int
    }
    class Doctor {
        -str _specialty
        -int _consultation_fee
        -int _consultations_done
        +calculate_pay() int
        +introduce() str
    }
    class Nurse {
        -str _ward
        -int _night_shifts
        +add_night_shift()
        +calculate_pay() int
        +introduce() str
    }
    class Appointment {
        -str _id
        -datetime _when
        -AppointmentStatus _status
        +confirm()
        +cancel()
        +complete() Bill
    }
    class Bill {
        -str _bill_id
        -int _amount_due
        +amount_paid int
        +balance int
        +status BillStatus
        +add_payment(Payment) str
    }
    class Payment {
        <<abstract>>
        -int _amount
        +process()* str
    }
    class CashPayment {
        -int _tendered
        +process() str
    }
    class MobileMoneyPayment {
        -str _phone
        -str _provider
        +process() str
    }
    class InsurancePayment {
        -str _insurer
        -str _policy
        +process() str
    }
    class Clinic {
        -str _name
        +register_patient() Patient
        +hire(Staff) Staff
        +schedule() Appointment
        +payroll() dict
    }

    Person <|-- Patient
    Person <|-- Staff
    Staff <|-- Doctor
    Staff <|-- Nurse
    Payment <|-- CashPayment
    Payment <|-- MobileMoneyPayment
    Payment <|-- InsurancePayment

    Clinic o-- "0..*" Patient : registers
    Clinic o-- "0..*" Staff : employs
    Clinic o-- "0..*" Appointment : schedules
    Bill *-- "0..*" Payment : composed of
    Appointment "0..*" --> "1" Patient : for
    Appointment "0..*" --> "1" Doctor : with
    Appointment "1" --> "0..1" Bill : generates
    Patient "1" --> "0..*" Bill : owes
```

## Relationship types used
| Type | Where | Why |
|---|---|---|
| Inheritance (is-a) | Person→Patient/Staff→Doctor/Nurse; Payment→Cash/MobileMoney/Insurance | Genuine "is-a" relationships sharing behaviour |
| Aggregation (hollow diamond) | Clinic→Patient, Staff, Appointment | Parts can exist independently of the clinic |
| Composition (filled diamond) | Bill→Payment | A payment has no meaning outside its bill |
| Association | Appointment→Patient/Doctor; Appointment→Bill; Patient→Bill | Objects reference each other without ownership |

## Milestone map
| Milestone | Where to find it |
|---|---|
| 1. Design & UML | This file |
| 2. Encapsulation & abstraction | `_private` attributes + `@property` validated setters in `people.py`, `billing.py`; `validation.py` |
| 3. Inheritance | `Person → Staff → Doctor/Nurse` (3 levels max); `Person → Patient`; `Payment` subclasses |
| 4. Polymorphism | `introduce()`, `calculate_pay()`, `Payment.process()`; `Clinic.payroll()` and `Bill.add_payment()` never check concrete types |
| 5. Integrity & testing | `test_clinic.py` (21 tests), `main.py` demo |

## Inheritance design risk (Milestone 3 discussion)
**Risk: the fragile base class problem.** A change in a base class (e.g. altering how `Person` validates names) silently affects every subclass, and deep hierarchies make this hard to trace.

**How it was avoided:**
1. The hierarchy is shallow (at most three levels).
2. Base classes are abstract and hold only stable, shared behaviour (validation, IDs); variable behaviour (`calculate_pay`, `process`, `introduce`) is deferred to subclasses.
3. Subclasses call `super().__init__()` and use public setters instead of touching the parent's private fields.
4. Things that are *has-a* rather than *is-a* use composition (`Bill` holds `Payment`s; `Appointment` holds a `Doctor` and `Patient`) instead of inheritance.

## Polymorphism and extensibility
To add a `CardPayment`, subclass `Payment` and implement `process()`. `Bill`, `Clinic` and the tests need **no changes**. The same holds for a new staff type such as `Pharmacist(Staff)`: `payroll()` works immediately.

## Running
```
python3 main.py                 # demo for the presentation
python3 -m unittest test_clinic -v   # run the tests
```
