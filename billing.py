"""Billing: Bill owns its Payments (composition); Payment is polymorphic."""
import itertools
from abc import ABC, abstractmethod
from enum import Enum

from validation import (
    ValidationError, IllegalStateError, OverpaymentError,
    require_text, require_positive_amount, require_phone,
)


class Payment(ABC):
    """Abstract payment: Bill only ever talks to this interface."""

    def __init__(self, amount):
        self._amount = require_positive_amount(amount, "payment amount")

    @property
    def amount(self):
        return self._amount

    @abstractmethod
    def process(self):
        """Validate/execute the payment and return a receipt line."""


class CashPayment(Payment):
    def __init__(self, amount, tendered=None):
        super().__init__(amount)
        tendered = amount if tendered is None else require_positive_amount(tendered, "tendered")
        if tendered < amount:
            raise ValidationError("Cash tendered is less than the amount paid.")
        self._tendered = tendered

    def process(self):
        change = self._tendered - self._amount
        return f"CASH  UGX {self._amount:,} received (change UGX {change:,})"


class MobileMoneyPayment(Payment):
    PROVIDERS = ("MTN", "AIRTEL")
    _refs = itertools.count(1000)

    def __init__(self, amount, phone, provider):
        super().__init__(amount)
        self._phone = require_phone(phone)
        provider = require_text(provider, "provider").upper()
        if provider not in self.PROVIDERS:
            raise ValidationError(f"provider must be one of {self.PROVIDERS}.")
        self._provider = provider

    def process(self):
        ref = f"MM{next(MobileMoneyPayment._refs)}"
        return f"{self._provider} MoMo UGX {self._amount:,} from {self._phone} (ref {ref})"


class InsurancePayment(Payment):
    def __init__(self, amount, insurer, policy_number):
        super().__init__(amount)
        self._insurer = require_text(insurer, "insurer")
        self._policy = require_text(policy_number, "policy_number")

    def process(self):
        return f"INSURANCE claim UGX {self._amount:,} to {self._insurer} (policy {self._policy})"


class BillStatus(Enum):
    UNPAID = "UNPAID"
    PARTIALLY_PAID = "PARTIALLY_PAID"
    PAID = "PAID"


class Bill:
    _ids = itertools.count(1)

    def __init__(self, patient, amount_due, description):
        self._bill_id = f"B{next(Bill._ids):03d}"
        self._patient = patient
        self._amount_due = require_positive_amount(amount_due, "amount_due")
        self._description = require_text(description, "description")
        self._payments = []          # composition: payments live and die with the bill

    @property
    def bill_id(self):
        return self._bill_id

    @property
    def patient(self):
        return self._patient

    @property
    def amount_due(self):
        return self._amount_due

    @property
    def payments(self):
        return tuple(self._payments)

    @property
    def amount_paid(self):
        return sum(p.amount for p in self._payments)

    @property
    def balance(self):
        return self._amount_due - self.amount_paid

    @property
    def status(self):
        if self.balance == 0:
            return BillStatus.PAID
        return BillStatus.PARTIALLY_PAID if self._payments else BillStatus.UNPAID

    def add_payment(self, payment):
        if not isinstance(payment, Payment):
            raise ValidationError("add_payment expects a Payment object.")
        if self.status is BillStatus.PAID:
            raise IllegalStateError(f"Bill {self._bill_id} is already fully paid.")
        if payment.amount > self.balance:
            raise OverpaymentError(
                f"Payment of UGX {payment.amount:,} exceeds balance of UGX {self.balance:,}.")
        receipt = payment.process()          # polymorphic call
        self._payments.append(payment)
        return receipt

    def __str__(self):
        return (f"Bill {self._bill_id} [{self._description}] due UGX {self._amount_due:,}, "
                f"paid UGX {self.amount_paid:,}, balance UGX {self.balance:,} ({self.status.value})")
