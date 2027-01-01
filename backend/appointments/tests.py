from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from patients.models import Patient
from .models import Visit


class OutpatientDeskTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.reception = users.create_user('front-desk')
        cls.reception.groups.add(Group.objects.create(name='Receptionist'))
        doctors = Group.objects.create(name='Doctor')
        cls.doctor = users.create_user('doctor-one')
        cls.doctor.groups.add(doctors)
        cls.other = users.create_user('doctor-two')
        cls.other.groups.add(doctors)

    def test_login_and_role_specific_pages(self):
        self.assertNotContains(self.client.get(reverse('login')), 'aria-label="Staff workspace"')
        first = Patient.objects.create(full_name='April Example')
        second = Patient.objects.create(full_name='Winter Example')
        Visit.objects.create(patient=first, doctor=self.doctor, status=Visit.Status.COMPLETED)
        Visit.objects.create(patient=second, doctor=self.other, status=Visit.Status.COMPLETED)

        self.client.force_login(self.reception)
        self.assertRedirects(self.client.get(reverse('login')), reverse('queue'))
        directory = self.client.get(reverse('directory'), {'q': 'april'})
        self.assertContains(directory, 'April Example')
        self.assertNotContains(directory, 'Winter Example')
        self.assertContains(directory, reverse('book_patient', args=[first.pk]))
        self.assertContains(self.client.get(reverse('history')), 'Winter Example')

        self.client.force_login(self.doctor)
        self.assertEqual(self.client.get(reverse('directory')).status_code, 403)
        history = self.client.get(reverse('history'))
        self.assertContains(history, 'April Example')
        self.assertNotContains(history, 'Winter Example')
        self.assertNotContains(history, 'Patient directory')

    def test_register_book_and_complete(self):
        self.assertRedirects(self.client.get('/'), '/login/?next=/')
        self.client.force_login(self.reception)
        self.client.post(reverse('register'), {'full_name': '   '})
        self.assertFalse(Patient.objects.exists())
        response = self.client.post(reverse('register'), {'full_name': 'Robin Example'}, follow=True)
        patient = Patient.objects.get()
        self.assertContains(response, 'Book a walk-in visit')
        self.assertEqual(response.context['form'].initial['patient'], patient)
        self.client.post(reverse('book'), {'patient': patient.pk, 'doctor': self.reception.pk})
        self.assertFalse(Visit.objects.exists())
        response = self.client.post(reverse('book'), {'patient': patient.pk, 'doctor': self.doctor.pk}, follow=True)
        self.assertContains(response, 'Robin Example')
        visit = Visit.objects.get()
        update = reverse('advance', args=[visit.pk])
        self.assertEqual(self.client.post(update, {'current_status': 'waiting'}).status_code, 403)
        self.client.force_login(self.other)
        self.assertNotContains(self.client.get('/'), 'Robin Example')
        self.assertEqual(self.client.post(update, {'current_status': 'waiting'}).status_code, 404)
        self.client.force_login(self.doctor)
        self.assertEqual(self.client.get(reverse('register')).status_code, 403)
        for expected, label in [('waiting', 'In consultation'), ('waiting', 'In consultation'), ('in_progress', 'Completed')]:
            response = self.client.post(update, {'current_status': expected}, follow=True)
            self.assertContains(response, label)
        visit.refresh_from_db()
        self.assertEqual(visit.status, Visit.Status.COMPLETED)
