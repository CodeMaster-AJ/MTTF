import os
import secrets

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from appointments.models import Visit
from patients.models import Patient


class Command(BaseCommand):
    help = 'Create two local demo logins and a synthetic walk-in visit once.'

    def handle(self, *args, **options):
        database = settings.DATABASES['default']
        if not settings.DEBUG or database['ENGINE'] != 'django.db.backends.sqlite3':
            raise CommandError('Run setup_demo only in local development with SQLite.')

        credentials = settings.BASE_DIR.parent / '.env.demo'
        roles = {'demo.reception': 'Receptionist', 'demo.doctor': 'Doctor'}
        users = get_user_model().objects
        if credentials.exists() or users.filter(username__in=roles).exists():
            raise CommandError('Demo setup already exists. Check .env.demo or manage accounts in Django Admin.')

        # Exclusive creation protects existing files. Only the owner can read the logins.
        fd = os.open(credentials, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        try:
            with transaction.atomic(), os.fdopen(fd, 'w') as output:
                for username, role in roles.items():
                    password = secrets.token_urlsafe(15)
                    user = users.create_user(username, password=password)
                    group, _ = Group.objects.get_or_create(name=role)
                    user.groups.add(group)
                    key = username.replace('.', '_').upper()
                    output.write(f'{key}_USERNAME={username}\n{key}_PASSWORD={password}\n')
                patient = Patient.objects.create(full_name='Robin Example')
                Visit.objects.create(patient=patient, doctor=users.get(username='demo.doctor'))
        except Exception:
            credentials.unlink(missing_ok=True)
            raise
        self.stdout.write('Created two demo logins in .env.demo and one synthetic visit.')
