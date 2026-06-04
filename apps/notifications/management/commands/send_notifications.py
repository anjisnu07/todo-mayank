from django.core.management.base import BaseCommand

from apps.notifications.tasks import (
    send_daily_digest,
    send_due_date_reminders,
    send_overdue_alerts,
)


class Command(BaseCommand):
    help = 'Manually trigger notification tasks (bypasses Celery, runs synchronously).'

    def add_arguments(self, parser):
        parser.add_argument(
            '--type',
            choices=['due_reminders', 'daily_digest', 'overdue_alerts', 'all'],
            default='all',
            help='Which notification type to send.',
        )

    def handle(self, *args, **options):
        notification_type = options['type']

        if notification_type in ('due_reminders', 'all'):
            self.stdout.write('Sending due-date reminders...')
            result = send_due_date_reminders.apply().get()
            self.stdout.write(self.style.SUCCESS(f'  Done: {result}'))

        if notification_type in ('daily_digest', 'all'):
            self.stdout.write('Sending daily digests...')
            result = send_daily_digest.apply().get()
            self.stdout.write(self.style.SUCCESS(f'  Done: {result}'))

        if notification_type in ('overdue_alerts', 'all'):
            self.stdout.write('Sending overdue alerts...')
            result = send_overdue_alerts.apply().get()
            self.stdout.write(self.style.SUCCESS(f'  Done: {result}'))

        self.stdout.write(self.style.SUCCESS('All notifications dispatched.'))
