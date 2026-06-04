import logging
from celery import shared_task
from django.utils import timezone
from datetime import timedelta

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_due_date_reminders(self):
    """
    Send reminder emails for tasks due within the next 24 hours.
    Runs every hour via Celery beat.
    """
    from apps.tasks.models import Task
    from apps.users.models import User
    from .emails import send_due_date_reminder_email

    now = timezone.now()
    window_end = now + timedelta(hours=24)

    tasks = (
        Task.objects
        .select_related('owner')
        .filter(
            is_deleted=False,
            due_date__gte=now,
            due_date__lte=window_end,
        )
        .exclude(status__in=['completed', 'cancelled'])
    )

    sent = 0
    errors = 0
    for task in tasks:
        try:
            send_due_date_reminder_email(task.owner, task)
            sent += 1
        except Exception as exc:
            errors += 1
            logger.error('Failed to send due-date reminder for task %s: %s', task.id, exc)

    logger.info('Due-date reminders: sent=%d errors=%d', sent, errors)
    return {'sent': sent, 'errors': errors}


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_daily_digest(self):
    """
    Send each active user a morning digest of their pending/in-progress tasks.
    Runs at 08:00 daily via Celery beat.
    """
    from apps.tasks.models import Task
    from apps.users.models import User
    from .emails import send_daily_digest_email

    today = timezone.now().date()
    active_users = User.objects.filter(is_active=True)

    sent = 0
    errors = 0
    for user in active_users:
        tasks = list(
            Task.objects
            .filter(
                owner=user,
                is_deleted=False,
            )
            .exclude(status__in=['completed', 'cancelled'])
            .order_by('due_date', '-priority')
        )

        if not tasks:
            continue

        try:
            send_daily_digest_email(user, tasks)
            sent += 1
        except Exception as exc:
            errors += 1
            logger.error('Failed to send daily digest for user %s: %s', user.email, exc)

    logger.info('Daily digest: sent=%d errors=%d', sent, errors)
    return {'sent': sent, 'errors': errors}


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_overdue_alerts(self):
    """
    Send alerts for tasks that are past their due date and not finished.
    Runs every hour at :30 via Celery beat.
    """
    from apps.tasks.models import Task
    from apps.users.models import User
    from .emails import send_overdue_alert_email
    from django.db.models import Count

    now = timezone.now()

    overdue_tasks = (
        Task.objects
        .select_related('owner')
        .filter(
            is_deleted=False,
            due_date__lt=now,
        )
        .exclude(status__in=['completed', 'cancelled'])
        .order_by('owner_id', 'due_date')
    )

    # Group by owner
    owner_tasks: dict = {}
    for task in overdue_tasks:
        owner_tasks.setdefault(task.owner, []).append(task)

    sent = 0
    errors = 0
    for user, tasks in owner_tasks.items():
        try:
            send_overdue_alert_email(user, tasks)
            sent += 1
        except Exception as exc:
            errors += 1
            logger.error('Failed to send overdue alert for user %s: %s', user.email, exc)

    logger.info('Overdue alerts: sent=%d errors=%d', sent, errors)
    return {'sent': sent, 'errors': errors}


@shared_task(bind=True, max_retries=3, default_retry_delay=30)
def send_task_completion_notification(self, task_id):
    """
    Send a confirmation email when a task is marked complete.
    Triggered immediately from the task update view.
    """
    from apps.tasks.models import Task
    from .emails import send_task_completion_email

    try:
        task = Task.all_objects.select_related('owner').get(id=task_id)
        send_task_completion_email(task.owner, task)
        logger.info('Completion notification sent for task %s', task_id)
        return {'task_id': task_id, 'sent': True}
    except Task.DoesNotExist:
        logger.warning('Task %s not found for completion notification', task_id)
        return {'task_id': task_id, 'sent': False}
    except Exception as exc:
        logger.error('Error sending completion notification for task %s: %s', task_id, exc)
        raise self.retry(exc=exc)
