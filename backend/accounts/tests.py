from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import Client, TestCase
from django.urls import reverse


class AccountSessionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user_model = get_user_model()
        cls.password = 'local-test-password'
        cls.first_user = user_model.objects.create_user('staff-one', password=cls.password)
        cls.second_user = user_model.objects.create_user('staff-two', password=cls.password)
        cls.first_user.groups.add(Group.objects.create(name='Example role'))

    def test_login_requires_csrf_and_valid_credentials(self):
        client = Client(enforce_csrf_checks=True)
        payload = {'username': self.first_user.username, 'password': self.password}

        response = client.post(reverse('accounts:login'), payload, content_type='application/json')
        self.assertEqual(response.status_code, 403)

        token = client.get(reverse('accounts:csrf')).json()['csrfToken']
        payload['password'] = 'wrong-password'
        response = client.post(
            reverse('accounts:login'), payload, content_type='application/json', HTTP_X_CSRFTOKEN=token
        )
        self.assertEqual(response.status_code, 401)
        self.assertEqual(client.get(reverse('accounts:me')).status_code, 403)

    def test_accounts_have_independent_sessions_and_roles(self):
        first_client = Client(enforce_csrf_checks=True)
        second_client = Client(enforce_csrf_checks=True)

        for client, user in [(first_client, self.first_user), (second_client, self.second_user)]:
            token = client.get(reverse('accounts:csrf')).json()['csrfToken']
            response = client.post(
                reverse('accounts:login'),
                {'username': user.username, 'password': self.password},
                content_type='application/json',
                HTTP_X_CSRFTOKEN=token,
            )
            self.assertEqual(response.status_code, 204)

        first_profile = first_client.get(reverse('accounts:me')).json()
        second_profile = second_client.get(reverse('accounts:me')).json()
        self.assertEqual(first_profile['id'], self.first_user.pk)
        self.assertEqual(first_profile['roles'], ['Example role'])
        self.assertEqual(second_profile['id'], self.second_user.pk)
        self.assertEqual(second_profile['roles'], [])

        self.assertEqual(first_client.post(reverse('accounts:logout')).status_code, 403)
        token = first_client.get(reverse('accounts:csrf')).json()['csrfToken']
        self.assertEqual(first_client.post(reverse('accounts:logout'), HTTP_X_CSRFTOKEN=token).status_code, 204)
        self.assertEqual(first_client.get(reverse('accounts:me')).status_code, 403)
        self.assertEqual(second_client.get(reverse('accounts:me')).status_code, 200)
