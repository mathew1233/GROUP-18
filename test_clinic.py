import unittest
from datetime import datetime, timedelta

from clinic import Clinic
from people import Person, Staff, Doctor, Nurse
from appointments import AppointmentStatus
from billing import (Bill, BillStatus, Payment, CashPayment,
                     MobileMoneyPayment, InsurancePayment)
from validation import ValidationError, IllegalStateError, OverpaymentError


def future(hours=24):
    return datetime.now() + timedelta(hours=hours)


class Base(unittest.TestCase):
    def setUp(self):
        self.clinic = Clinic("Test Clinic")
        self.doctor = self.clinic.hire(Doctor("Sarah", "0772123456", 1_000_000, "GP", 50_000))
        self.nurse = self.clinic.hire(Nurse("Peter", "0701234567", 500_000, "ER", 2))
        self.patient = self.clinic.register_patient("Joan", "0752111222")

    def completed_bill(self):
        a = self.clinic.schedule(self.patient, self.doctor, future())
        a.confirm()
        return a.complete()


class TestEncapsulation(Base):
    def test_empty_name_rejected(self):
        with self.assertRaises(ValidationError):
            self.clinic.register_patient("   ", "0752111222")

    def test_bad_phone_rejected(self):
        with self.assertRaises(ValidationError):
            self.clinic.register_patient("Ann", "12345")

    def test_non_positive_fee_rejected(self):
        with self.assertRaises(ValidationError):
            Doctor("X", "0772123456", 1_000, "GP", 0)

    def test_name_setter_validates(self):
        with self.assertRaises(ValidationError):
            self.patient.name = ""

    def test_collections_are_read_only_copies(self):
        self.assertIsInstance(self.patient.appointments, tuple)


class TestInheritance(Base):
    def test_hierarchy(self):
        self.assertIsInstance(self.doctor, Staff)
        self.assertIsInstance(self.doctor, Person)
        self.assertIsInstance(self.patient, Person)

    def test_abstract_classes_cannot_be_instantiated(self):
        with self.assertRaises(TypeError):
            Person("A", "0772123456")
        with self.assertRaises(TypeError):
            Staff("A", "0772123456", 1000)
        with self.assertRaises(TypeError):
            Payment(100)


class TestPolymorphism(Base):
    def test_introduce_differs_by_type(self):
        texts = {p.introduce() for p in (self.doctor, self.nurse, self.patient)}
        self.assertEqual(len(texts), 3)

    def test_payroll_uses_each_pay_rule(self):
        self.completed_bill()
        pay = self.clinic.payroll()
        self.assertEqual(pay["Sarah"], 1_000_000 + 15_000)   # 30% of one 50,000 fee
        self.assertEqual(pay["Peter"], 500_000 + 2 * 20_000)

    def test_mixed_payment_types_on_one_bill(self):
        bill = self.completed_bill()
        for p in (CashPayment(10_000),
                  MobileMoneyPayment(20_000, "0752111222", "airtel"),
                  InsurancePayment(20_000, "Jubilee", "J1")):
            bill.add_payment(p)
        self.assertEqual(bill.status, BillStatus.PAID)


class TestIntegrity(Base):
    def test_no_negative_or_zero_payment(self):
        for bad in (-1, 0):
            with self.assertRaises(ValidationError):
                CashPayment(bad)

    def test_overpayment_blocked(self):
        bill = self.completed_bill()
        with self.assertRaises(OverpaymentError):
            bill.add_payment(CashPayment(50_001))
        self.assertEqual(bill.balance, 50_000)

    def test_cannot_pay_settled_bill(self):
        bill = self.completed_bill()
        bill.add_payment(CashPayment(50_000))
        with self.assertRaises(IllegalStateError):
            bill.add_payment(CashPayment(1))

    def test_partial_payment_status(self):
        bill = self.completed_bill()
        self.assertEqual(bill.status, BillStatus.UNPAID)
        bill.add_payment(CashPayment(10_000))
        self.assertEqual(bill.status, BillStatus.PARTIALLY_PAID)
        self.assertEqual(self.patient.outstanding_balance(), 40_000)

    def test_cash_tendered_must_cover_amount(self):
        with self.assertRaises(ValidationError):
            CashPayment(1_000, tendered=500)

    def test_unknown_mobile_provider_rejected(self):
        with self.assertRaises(ValidationError):
            MobileMoneyPayment(1_000, "0752111222", "Zoom")

    def test_illegal_transitions(self):
        a = self.clinic.schedule(self.patient, self.doctor, future())
        with self.assertRaises(IllegalStateError):
            a.complete()                       # not confirmed yet
        a.confirm()
        a.complete()
        with self.assertRaises(IllegalStateError):
            a.cancel()                         # already completed
        with self.assertRaises(IllegalStateError):
            a.confirm()

    def test_cancelled_is_final(self):
        a = self.clinic.schedule(self.patient, self.doctor, future())
        a.cancel()
        self.assertEqual(a.status, AppointmentStatus.CANCELLED)
        with self.assertRaises(IllegalStateError):
            a.confirm()

    def test_past_appointment_rejected(self):
        with self.assertRaises(ValidationError):
            self.clinic.schedule(self.patient, self.doctor, datetime.now() - timedelta(days=1))

    def test_double_booking_blocked_but_allowed_after_cancel(self):
        t = future()
        first = self.clinic.schedule(self.patient, self.doctor, t)
        with self.assertRaises(IllegalStateError):
            self.clinic.schedule(self.patient, self.doctor, t)
        first.cancel()
        self.clinic.schedule(self.patient, self.doctor, t)

    def test_unregistered_patient_rejected(self):
        other = Clinic("Other").register_patient("Zed", "0752000000")
        with self.assertRaises(IllegalStateError):
            self.clinic.schedule(other, self.doctor, future())


if __name__ == "__main__":
    unittest.main(verbosity=2)
