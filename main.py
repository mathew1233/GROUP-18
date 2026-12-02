"""Live demo for the presentation: python main.py"""
from datetime import datetime, timedelta

from clinic import Clinic
from people import Doctor, Nurse
from billing import CashPayment, MobileMoneyPayment, InsurancePayment
from validation import ClinicError


def attempt(label, action):
    """Show that bad operations are rejected."""
    try:
        action()
        print(f"  [UNEXPECTED] {label} succeeded")
    except ClinicError as e:
        print(f"  [BLOCKED] {label}: {e}")


def main():
    clinic = Clinic("Mengo Community Clinic")

    print("== Staff (polymorphic introduce) ==")
    doctor = clinic.hire(Doctor("Sarah Namatovu", "0772123456", 1_500_000, "Paediatrics", 50_000))
    nurse = clinic.hire(Nurse("Peter Okello", "0701234567", 800_000, "Maternity", night_shifts=4))
    for s in clinic.staff:
        print(" ", s.introduce())

    print("\n== Booking and lifecycle ==")
    joan = clinic.register_patient("Joan Akello", "0752111222")
    when = datetime.now() + timedelta(days=1)
    appt = clinic.schedule(joan, doctor, when)
    appt.confirm()
    bill = appt.complete()
    print(" ", appt)
    print(" ", bill)

    print("\n== Polymorphic payments ==")
    for payment in (CashPayment(10_000, tendered=20_000),
                    MobileMoneyPayment(20_000, "0752111222", "MTN"),
                    InsurancePayment(20_000, "Jubilee Insurance", "JB-4421")):
        print(" ", bill.add_payment(payment))
    print(" ", bill)

    print("\n== Data integrity ==")
    attempt("empty patient name", lambda: clinic.register_patient("  ", "0752111222"))
    attempt("bad phone", lambda: clinic.register_patient("Ann", "123"))
    attempt("negative payment", lambda: CashPayment(-5))
    attempt("pay a settled bill", lambda: bill.add_payment(CashPayment(1_000)))
    appt2 = clinic.schedule(joan, doctor, when + timedelta(hours=2))
    attempt("complete before confirming", appt2.complete)
    attempt("double-book doctor", lambda: clinic.schedule(joan, doctor, when + timedelta(hours=2)))
    attempt("cancel completed visit", appt.cancel)

    print("\n== Payroll (polymorphic calculate_pay) ==")
    for name, pay in clinic.payroll().items():
        print(f"  {name}: UGX {pay:,}")
    print(f"\nTotal outstanding: UGX {clinic.total_outstanding():,}")


if __name__ == "__main__":
    main()
