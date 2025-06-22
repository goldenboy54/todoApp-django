from django.core.management.base import BaseCommand
from django.utils import timezone
from django.core.mail import send_mail
from taskapp.models import Task
from datetime import timedelta

class Command(BaseCommand):
    help = 'Send email reminders for upcoming and overdue tasks.'

    def handle(self, *args, **kwargs):
        now = timezone.now()
        upcoming_time = now + timedelta(hours=24)

        upcoming_tasks = Task.objects.filter(
            completed=False,
            due_date__range=(now, upcoming_time)
        )

        overdue_tasks = Task.objects.filter(
            completed=False,
            due_date__lt=now
        )

        notified_users = set()

        for task in upcoming_tasks:
            subject = f"Reminder: Task '{task.title}' is due soon"
            message = f"Hi {task.user.full_name},\n\nYour task \"{task.title}\" is due on {task.due_date}.\n\nDon't forget to complete it!"
            send_mail(subject, message, None, [task.user.email])
            notified_users.add(task.user.email)

        for task in overdue_tasks:
            subject = f"Overdue: Task '{task.title}' is past due"
            message = f"Hi {task.user.full_name},\n\nYour task \"{task.title}\" was due on {task.due_date} and is now overdue.\n\nPlease complete it as soon as possible."
            send_mail(subject, message, None, [task.user.email])
            notified_users.add(task.user.email)

        self.stdout.write(self.style.SUCCESS(f"Reminders sent to {len(notified_users)} users."))
