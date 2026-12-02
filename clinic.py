"""Clinic: aggregates patients, staff and appointments."""
from validation import ValidationError, IllegalStateError
from people import Patient, Staff, Doctor
from appointments import Appointment, AppointmentStatus


class Clinic:
    def __init__(self, name):
        from validation import require_text
        self._name = require_text(name, "clinic name")
        self._patients = {}
        self._staff = {}
        self._appointments = []

    @property
    def name(self):
        return self._name

    @property
    def patients(self):
        return tuple(self._patients.values())

    @property
    def staff(self):
        return tuple(self._staff.values())

    @property
    def appointments(self):
        return tuple(self._appointments)

    def register_patient(self, name, phone):
        patient = Patient(name, phone)
        self._patients[patient.patient_id] = patient
        return patient

    def hire(self, staff_member):
        if not isinstance(staff_member, Staff):
            raise ValidationError("Only Staff objects can be hired.")
        self._staff[staff_member.staff_id] = staff_member
        return staff_member

    def schedule(self, patient, doctor, when):
        if patient.patient_id not in self._patients:
            raise IllegalStateError("Patient is not registered at this clinic.")
        if not isinstance(doctor, Doctor) or doctor.staff_id not in self._staff:
            raise IllegalStateError("Doctor is not employed at this clinic.")
        for a in self._appointments:
            if (a.doctor is doctor and a.when == when
                    and a.status is not AppointmentStatus.CANCELLED):
                raise IllegalStateError("Doctor is already booked at that time.")
        appointment = Appointment(patient, doctor, when)
        self._appointments.append(appointment)
        patient._add_appointment(appointment)
        return appointment

    def payroll(self):
        """Polymorphism: same call, different pay rules per staff type."""
        return {s.name: s.calculate_pay() for s in self._staff.values()}

    def total_outstanding(self):
        return sum(p.outstanding_balance() for p in self._patients.values())
