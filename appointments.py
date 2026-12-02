"""Appointment with an enforced state machine (Milestone 5)."""
import itertools
from datetime import datetime
from enum import Enum

from validation import ValidationError, IllegalStateError
from people import Patient, Doctor
from billing import Bill


class AppointmentStatus(Enum):
    SCHEDULED = "SCHEDULED"
    CONFIRMED = "CONFIRMED"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


_ALLOWED = {
    AppointmentStatus.SCHEDULED: {AppointmentStatus.CONFIRMED, AppointmentStatus.CANCELLED},
    AppointmentStatus.CONFIRMED: {AppointmentStatus.COMPLETED, AppointmentStatus.CANCELLED},
    AppointmentStatus.COMPLETED: set(),
    AppointmentStatus.CANCELLED: set(),
}


class Appointment:
    _ids = itertools.count(1)

    def __init__(self, patient, doctor, when):
        if not isinstance(patient, Patient):
            raise ValidationError("patient must be a Patient.")
        if not isinstance(doctor, Doctor):
            raise ValidationError("doctor must be a Doctor.")
        if not isinstance(when, datetime) or when <= datetime.now():
            raise ValidationError("Appointment time must be a future datetime.")
        self._id = f"A{next(Appointment._ids):03d}"
        self._patient, self._doctor, self._when = patient, doctor, when
        self._status = AppointmentStatus.SCHEDULED
        self._bill = None

    @property
    def appointment_id(self):
        return self._id

    @property
    def patient(self):
        return self._patient

    @property
    def doctor(self):
        return self._doctor

    @property
    def when(self):
        return self._when

    @property
    def status(self):
        return self._status

    @property
    def bill(self):
        return self._bill

    def _transition(self, target):
        if target not in _ALLOWED[self._status]:
            raise IllegalStateError(
                f"Illegal transition {self._status.value} -> {target.value} for {self._id}.")
        self._status = target

    def confirm(self):
        self._transition(AppointmentStatus.CONFIRMED)

    def cancel(self):
        self._transition(AppointmentStatus.CANCELLED)

    def complete(self):
        """Complete the visit; automatically issues the consultation bill."""
        self._transition(AppointmentStatus.COMPLETED)
        self._doctor._record_consultation()
        self._bill = Bill(self._patient, self._doctor.consultation_fee,
                          f"Consultation with Dr. {self._doctor.name}")
        self._patient._add_bill(self._bill)
        return self._bill

    def __str__(self):
        return (f"{self._id} {self._when:%Y-%m-%d %H:%M} {self._patient.name} "
                f"with Dr. {self._doctor.name} [{self._status.value}]")
