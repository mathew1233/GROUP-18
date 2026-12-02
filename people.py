"""Person hierarchy (Milestones 2, 3 and 4).

Person (abstract)
 |-- Patient
 |-- Staff (abstract)
      |-- Doctor
      |-- Nurse
"""
import itertools
from abc import ABC, abstractmethod

from validation import (
    require_text, require_phone, require_positive_amount, require_non_negative_int,
)


class Person(ABC):
    """Abstract base class: shared, validated identity data."""

    def __init__(self, name, phone):
        self.name = name          # goes through the validated setter
        self.phone = phone

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = require_text(value, "name")

    @property
    def phone(self):
        return self._phone

    @phone.setter
    def phone(self, value):
        self._phone = require_phone(value)

    @abstractmethod
    def introduce(self):
        """Every kind of person introduces themselves differently."""

    def __str__(self):
        return self.introduce()


class Patient(Person):
    _ids = itertools.count(1)

    def __init__(self, name, phone):
        super().__init__(name, phone)
        self._patient_id = f"P{next(Patient._ids):03d}"
        self._appointments = []
        self._bills = []

    @property
    def patient_id(self):
        return self._patient_id

    @property
    def appointments(self):
        return tuple(self._appointments)      # read-only copy

    @property
    def bills(self):
        return tuple(self._bills)

    def outstanding_balance(self):
        return sum(bill.balance for bill in self._bills)

    # "Protected" hooks used by Appointment / Clinic only
    def _add_appointment(self, appointment):
        self._appointments.append(appointment)

    def _add_bill(self, bill):
        self._bills.append(bill)

    def introduce(self):
        return f"Patient {self._patient_id}: {self.name} ({self.phone})"


class Staff(Person, ABC):
    """Abstract employee. Subclasses must define how they are paid."""
    _ids = itertools.count(1)

    def __init__(self, name, phone, base_salary):
        super().__init__(name, phone)
        self._staff_id = f"S{next(Staff._ids):03d}"
        self.base_salary = base_salary

    @property
    def staff_id(self):
        return self._staff_id

    @property
    def base_salary(self):
        return self._base_salary

    @base_salary.setter
    def base_salary(self, value):
        self._base_salary = require_positive_amount(value, "base_salary")

    @abstractmethod
    def calculate_pay(self):
        """Monthly pay in UGX."""


class Doctor(Staff):
    COMMISSION_RATE = 0.30   # share of consultation fees earned

    def __init__(self, name, phone, base_salary, specialty, consultation_fee):
        super().__init__(name, phone, base_salary)
        self.specialty = specialty
        self.consultation_fee = consultation_fee
        self._consultations_done = 0

    @property
    def specialty(self):
        return self._specialty

    @specialty.setter
    def specialty(self, value):
        self._specialty = require_text(value, "specialty")

    @property
    def consultation_fee(self):
        return self._consultation_fee

    @consultation_fee.setter
    def consultation_fee(self, value):
        self._consultation_fee = require_positive_amount(value, "consultation_fee")

    @property
    def consultations_done(self):
        return self._consultations_done

    def _record_consultation(self):
        self._consultations_done += 1

    def calculate_pay(self):
        commission = self._consultations_done * self._consultation_fee * self.COMMISSION_RATE
        return self.base_salary + round(commission)

    def introduce(self):
        return f"Dr. {self.name}, {self.specialty} specialist ({self.staff_id})"


class Nurse(Staff):
    NIGHT_SHIFT_ALLOWANCE = 20_000

    def __init__(self, name, phone, base_salary, ward, night_shifts=0):
        super().__init__(name, phone, base_salary)
        self.ward = ward
        self._night_shifts = require_non_negative_int(night_shifts, "night_shifts")

    @property
    def ward(self):
        return self._ward

    @ward.setter
    def ward(self, value):
        self._ward = require_text(value, "ward")

    @property
    def night_shifts(self):
        return self._night_shifts

    def add_night_shift(self):
        self._night_shifts += 1

    def calculate_pay(self):
        return self.base_salary + self._night_shifts * self.NIGHT_SHIFT_ALLOWANCE

    def introduce(self):
        return f"Nurse {self.name}, {self.ward} ward ({self.staff_id})"
