from time import sleep

from django.core.management.base import BaseCommand
from django.db import close_old_connections

from appointments.reminders import deliver_reminders


class Command(BaseCommand):
    help = 'Deliver due reminders to patient portals. Use --watch for a local minute-by-minute worker.'

    def add_arguments(self, parser):
        parser.add_argument('--watch', action='store_true')

    def handle(self, *args, **options):
        while True:
            close_old_connections()
            count = deliver_reminders()
            if count or not options['watch']:
                self.stdout.write(f'New portal reminders: {count}')
            if not options['watch']:
                return
            sleep(60)
