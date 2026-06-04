from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils import timezone


def _send(subject, recipient, template, context):
    context.setdefault('frontend_url', settings.FRONTEND_URL)
    context.setdefault('year', timezone.now().year)
    html_body = render_to_string(template, context)
    text_body = _strip_tags(html_body)
    send_mail(
        subject=subject,
        message=text_body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient],
        html_message=html_body,
        fail_silently=False,
    )


def _strip_tags(html):
    import re
    clean = re.compile(r'<[^>]+>')
    return re.sub(clean, '', html)


def send_due_date_reminder_email(user, task):
    _send(
        subject=f'[Todo] Reminder: "{task.title}" is due soon',
        recipient=user.email,
        template='emails/due_date_reminder.html',
        context={'user': user, 'task': task},
    )


def send_daily_digest_email(user, tasks):
    _send(
        subject=f'[Todo] Your tasks for today — {timezone.now().strftime("%B %d, %Y")}',
        recipient=user.email,
        template='emails/daily_digest.html',
        context={'user': user, 'tasks': tasks, 'today': timezone.now().date()},
    )


def send_overdue_alert_email(user, tasks):
    _send(
        subject=f'[Todo] You have {len(tasks)} overdue task(s)',
        recipient=user.email,
        template='emails/overdue_alert.html',
        context={'user': user, 'tasks': tasks},
    )


def send_task_completion_email(user, task):
    _send(
        subject=f'[Todo] Task completed: "{task.title}"',
        recipient=user.email,
        template='emails/task_completed.html',
        context={'user': user, 'task': task},
    )
