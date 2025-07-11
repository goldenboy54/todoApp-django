from django.core.management.base import BaseCommand #Class for creating custom management commands
from django.utils import timezone#Provide timezone-aware datetime operations 
from django.core.mail import send_mail#Django’s built-in function to send emails.
from taskapp.models import Task#Import the Task model to access task data.
from datetime import timedelta#Allows calculation of time differences (e.g., "24 hours from now").

class Command(BaseCommand):
    help = 'Send email reminders for upcoming and overdue tasks.'
    def handle(self, *args, **kwargs):
        # Get the current time and calculate the time 24 hours from now
        now = timezone.now()
        upcoming_time = now + timedelta(hours=24)
        # Query for tasks that are upcoming (due within the next 24 hours) and overdue (past due date)
        upcoming_tasks = Task.objects.filter(
            completed=False,
            due_date__range=(now, upcoming_time)
        )
        # Query for tasks that are overdue (past due date)
        overdue_tasks = Task.objects.filter(
            completed=False,
            due_date__lt=now
        )
        notified_users = set()
        # Send email reminders for upcoming and overdue tasks
        for task in upcoming_tasks:
            subject = f"Reminder: Task '{task.title}' is due soon"
            message = f"Hi {task.user.full_name},\n\nYour task \"{task.title}\" is due on {task.due_date}.\n\nDon't forget to complete it!"
            send_mail(subject, message, None, [task.user.email])
            notified_users.add(task.user.email)
        # Send email reminders for overdue tasks
        for task in overdue_tasks:
            subject = f"Overdue: Task '{task.title}' is past due"
            message = f"Hi {task.user.full_name},\n\nYour task \"{task.title}\" was due on {task.due_date} and is now overdue.\n\nPlease complete it as soon as possible."
            send_mail(subject, message, None, [task.user.email])
            notified_users.add(task.user.email)
        # Log the number of users notified
        self.stdout.write(self.style.SUCCESS(f"Reminders sent to {len(notified_users)} users."))
