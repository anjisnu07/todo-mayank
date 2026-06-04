import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')

app = Celery('todo_api')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

app.conf.beat_schedule = {
    'due-date-reminders': {
        'task': 'apps.notifications.tasks.send_due_date_reminders',
        'schedule': crontab(minute=0),
    },
    'daily-digest': {
        'task': 'apps.notifications.tasks.send_daily_digest',
        'schedule': crontab(hour=8, minute=0),
    },
    'overdue-alerts': {
        'task': 'apps.notifications.tasks.send_overdue_alerts',
        'schedule': crontab(minute=30),
    },
}

app.conf.task_routes = {
    'apps.notifications.tasks.*': {'queue': 'notifications'},
}
