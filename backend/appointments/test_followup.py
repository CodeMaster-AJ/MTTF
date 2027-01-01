from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from patients.models import Patient
from .models import Slot, Visit, visits_on
from .reminders import deliver_reminders


class AppointmentFollowupTests(TestCase):
    def setUp(self):
        users = get_user_model().objects
        self.user = users.create_user('portal-patient')
        self.user.groups.add(Group.objects.create(name='Patient'))
        self.patient = Patient.objects.create(account=self.user, full_name='Demo Patient')
        self.doctor = users.create_user('demo-clinician')
        self.doctor.groups.add(Group.objects.create(name='Doctor'))
        self.client.force_login(self.user)

    def booking(self, hours, status=Visit.Status.WAITING, doctor=None):
        doctor = doctor or self.doctor
        slot = Slot.objects.create(doctor=doctor, starts_at=timezone.now() + timedelta(hours=hours))
        return Visit.objects.create(doctor=doctor, patient=self.patient, slot=slot, status=status)

    def test_reminder_window_and_safe_retries(self):
        due = self.booking(2)
        self.booking(26)
        self.booking(-1)
        self.assertEqual(deliver_reminders(), 1)
        self.assertEqual(deliver_reminders(), 0)
        self.assertContains(self.client.get(reverse('portal')), 'Appointment reminder', count=1)
        self.client.post(reverse('visit_response', args=[due.pk]), {'action': 'confirm'})
        self.assertNotContains(self.client.get(reverse('portal')), 'Appointment reminder')
        due.refresh_from_db()
        self.assertIsNotNone(due.confirmed_at)

    def test_cancel_is_owner_only_and_frees_the_slot(self):
        visit = self.booking(1)
        other = get_user_model().objects.create_user('second-patient')
        other.groups.add(Group.objects.get(name='Patient'))
        Patient.objects.create(account=other, full_name='Other Patient')
        self.client.force_login(other)
        url = reverse('visit_response', args=[visit.pk])
        self.assertEqual(self.client.post(url, {'action': 'cancel'}).status_code, 404)
        self.assertNotContains(self.client.get(reverse('portal')), 'Appointment reminder')
        self.client.force_login(self.user)
        self.client.post(url, {'action': 'cancel'})
        self.client.post(url, {'action': 'cancel'})
        slot = visit.slot
        visit.refresh_from_db()
        self.assertEqual(visit.status, Visit.Status.CANCELLED)
        self.assertEqual(visit.cancelled_slot_time, slot.starts_at)
        self.assertFalse(Visit.objects.filter(visits_on(timezone.localdate()), pk=visit.pk).exists())
        self.client.post(reverse('reserve_own', args=[slot.pk]))
        self.assertNotEqual(Visit.objects.get(slot=slot).pk, visit.pk)

    def test_no_show_denominator_and_doctor_scope(self):
        self.assertEqual(self.client.get(reverse('attendance')).status_code, 403)
        self.client.force_login(self.doctor)
        self.assertIsNone(self.client.get(reverse('attendance')).context['rate'])
        self.booking(-2, Visit.Status.MISSED)
        self.booking(-3, Visit.Status.COMPLETED)
        self.booking(-1)
        self.booking(3)
        self.booking(-750, Visit.Status.MISSED)
        self.booking(-2, Visit.Status.MISSED, get_user_model().objects.create_user('another-doctor'))
        Visit.objects.create(doctor=self.doctor, patient=self.patient, status=Visit.Status.COMPLETED)
        response = self.client.get(reverse('attendance'))
        self.assertEqual(response.context['rate'], 50)
        self.assertEqual(response.context['unresolved'], 1)
