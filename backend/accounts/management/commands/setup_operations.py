import os
import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from appointments.models import Slot
from beds.models import Bed
from pharmacy.models import Batch
from patients.models import Patient


class Command(BaseCommand):
    help = 'Add local operations staff and synthetic presentation data after setup_demo.'

    def handle(self, *args, **options):
        if not settings.DEBUG or settings.DATABASES['default']['ENGINE'] != 'django.db.backends.sqlite3':
            raise CommandError('This command requires local development SQLite.')
        users = get_user_model().objects
        doctor = users.filter(username='demo.doctor', groups__name='Doctor').first()
        if not doctor:
            raise CommandError('Run setup_demo first.')
        roles = ['Nurse', 'Housekeeper', 'Pharmacist', 'Manager', 'Patient']
        names = ['demo.' + role.lower() for role in roles]
        path = settings.BASE_DIR.parent / '.env.operations'
        if path.exists() or users.filter(username__in=names).exists():
            raise CommandError('Operations setup already exists. Check .env.operations or use Django Admin.')
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        try:
            with transaction.atomic(), os.fdopen(fd, 'w') as output:
                for role, name in zip(roles, names):
                    password = secrets.token_urlsafe(16)
                    user = users.create_user(name, password=password)
                    group, _ = Group.objects.get_or_create(name=role)
                    user.groups.add(group)
                    output.write(f'{role.upper()}_USERNAME={name}\n{role.upper()}_PASSWORD={password}\n')
                Patient.objects.create(full_name='Taylor Example', account=users.get(username='demo.patient'))
                Bed.objects.get_or_create(ward='Demo Ward', number='01')
                Bed.objects.get_or_create(ward='Demo Ward', number='02')
                Batch.objects.get_or_create(medicine='Example stock', lot='DEMO-01', defaults={
                    'expiry': timezone.localdate() + timedelta(days=20), 'quantity': 8, 'low_stock_level': 10,
                })
                tomorrow = timezone.now() + timedelta(days=1)
                Slot.objects.get_or_create(doctor=doctor, starts_at=tomorrow.replace(hour=10, minute=0, second=0, microsecond=0))
        except Exception:
            path.unlink(missing_ok=True)
            raise
        self.stdout.write('Created five demo accounts in .env.operations and seeded the operations desks.')
