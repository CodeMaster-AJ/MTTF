from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from appointments.models import Slot, Visit
from beds.models import Bed
from patients.models import Patient
from pharmacy.models import Batch


class HospitalWorkflowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = {}
        for role in ['Nurse', 'Housekeeper', 'Pharmacist', 'Manager', 'Receptionist', 'Doctor']:
            user = get_user_model().objects.create_user(role.lower())
            user.groups.add(Group.objects.create(name=role))
            cls.staff[role] = user
        cls.patient = Patient.objects.create(full_name='Example Patient')

    def login(self, role):
        self.client.force_login(self.staff[role])

    def test_bed_turnover(self):
        bed = Bed.objects.create(ward='Example', number='01')
        def step(action):
            return self.client.post(reverse('bed_action', args=[bed.pk, action]), {'patient': self.patient.pk})
        self.login('Nurse')
        step('admit')
        bed.refresh_from_db()
        self.assertEqual(bed.patient, self.patient)
        step('prepare')
        step('discharge')
        self.assertEqual(step('clean').status_code, 403)
        self.login('Housekeeper')
        self.assertNotIn('patient_id', self.client.get('/api/beds/').json()[0])
        step('clean')
        bed.refresh_from_db()
        self.assertIsNone(bed.patient)
        self.assertEqual(bed.state, 'available')

    def test_inventory_guards_and_report(self):
        self.login('Pharmacist')
        batch = Batch.objects.create(medicine='Example', lot='01', expiry=timezone.localdate(), quantity=5)
        url = reverse('adjust_stock', args=[batch.pk])
        self.client.post(url, {'action': 'issue', 'units': 6})
        self.client.post(url, {'action': 'issue', 'units': 2})
        batch.refresh_from_db()
        self.assertEqual(batch.quantity, 3)
        batch.expiry -= timedelta(days=1)
        batch.save()
        self.client.post(url, {'action': 'issue', 'units': 1})
        batch.refresh_from_db()
        self.assertEqual(batch.quantity, 3)
        self.assertEqual(self.client.get('/api/reports/daily/').status_code, 403)
        self.login('Manager')
        self.assertEqual(self.client.get('/api/reports/daily/').json()['Expired batches with stock'], 1)
        self.assertContains(self.client.get('/reports/daily.csv'), 'Bed utilization')

    def test_slot_booking_and_missed_visit(self):
        self.login('Doctor')
        start = (timezone.now() + timedelta(days=1)).replace(minute=0, second=0, microsecond=0)
        self.client.post(reverse('publish'), {'doctor': self.staff['Doctor'].pk, 'starts_at': start})
        slot = Slot.objects.get()
        self.login('Receptionist')
        for _ in range(2):
            self.client.post(reverse('reserve', args=[slot.pk]), {'patient': self.patient.pk})
        visit = Visit.objects.get()
        self.assertEqual(self.client.get('/api/visits/').json(), [])
        slot.starts_at = timezone.now() - timedelta(hours=1)
        slot.save()
        self.client.post(reverse('missed', args=[slot.pk]))
        visit.refresh_from_db()
        self.assertEqual(visit.status, Visit.Status.MISSED)

    def test_patient_books_only_for_self(self):
        user = get_user_model().objects.create_user('example-patient')
        user.groups.add(Group.objects.create(name='Patient'))
        own = Patient.objects.create(full_name='Portal Example', account=user)
        Visit.objects.create(doctor=self.staff['Doctor'], patient=self.patient)
        slot = Slot.objects.create(doctor=self.staff['Doctor'], starts_at=timezone.now() + timedelta(days=1))
        self.client.force_login(user)
        self.assertRedirects(self.client.get('/'), reverse('portal'))
        self.client.post(reverse('reserve_own', args=[slot.pk]), {'patient': self.patient.pk})
        self.assertEqual(Visit.objects.get(slot=slot).patient, own)
        self.assertNotContains(self.client.get(reverse('portal')), self.patient.full_name)
        self.assertEqual(self.client.get('/api/visits/').status_code, 403)

    def test_role_landing_and_denials(self):
        for role, view in [('Nurse', 'beds'), ('Housekeeper', 'beds'), ('Pharmacist', 'inventory'), ('Manager', 'reports')]:
            self.login(role)
            self.assertRedirects(self.client.get('/'), reverse(view))
            self.assertEqual(self.client.get('/api/patients/').status_code, 403)
        self.login('Receptionist')
        self.assertEqual(self.client.get('/api/batches/').status_code, 403)
        self.assertEqual(self.client.get('/api/beds/').status_code, 403)
