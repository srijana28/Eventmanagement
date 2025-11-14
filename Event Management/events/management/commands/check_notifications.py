"""
Management command to check and send notifications for events and tasks.
Run this command periodically (e.g., via cron) to send reminders.
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth.models import User
from events.models import Event, Task, Notification
from datetime import timedelta


class Command(BaseCommand):
    help = 'Check and send notifications for events and tasks'

    def handle(self, *args, **options):
        now = timezone.now()
        notifications_sent = 0
        
        # Check event reminders
        upcoming_events = Event.objects.filter(
            start_date__gt=now,
            reminder_sent=False
        )
        
        for event in upcoming_events:
            if event.should_send_reminder():
                # Create notification
                Notification.objects.create(
                    user=event.user,
                    event=event,
                    notification_type='event_reminder',
                    message=f'Reminder: Your event "{event.title}" starts {event.get_reminder_minutes_before_display()} at {event.start_date.strftime("%Y-%m-%d %H:%M")}'
                )
                event.mark_reminder_sent()
                notifications_sent += 1
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Sent reminder for event: {event.title} to {event.user.username}'
                    )
                )
        
        # Check for events that just ended
        recent_ended_events = Event.objects.filter(
            end_date__lte=now,
            end_date__gte=now - timedelta(minutes=5)  # Within last 5 minutes
        )
        
        for event in recent_ended_events:
            # Check if notification already sent
            if not Notification.objects.filter(
                event=event,
                notification_type='event_ended',
                sent_at__gte=now - timedelta(minutes=10)
            ).exists():
                # Mark incomplete tasks as pending
                event.mark_incomplete_tasks_pending()
                
                # Create notification
                incomplete_count = event.task_set.exclude(status='completed').count()
                Notification.objects.create(
                    user=event.user,
                    event=event,
                    notification_type='event_ended',
                    message=f'Your event "{event.title}" has ended. {incomplete_count} task(s) marked as pending.'
                )
                notifications_sent += 1
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Sent event ended notification for: {event.title} to {event.user.username}'
                    )
                )
        
        # Check task reminders
        upcoming_tasks = Task.objects.filter(
            reminder_date__isnull=False,
            status__in=['pending', 'in_progress']
        ).select_related('event')
        
        for task in upcoming_tasks:
            if task.reminder_date and abs((now - task.reminder_date).total_seconds()) <= 60:
                # Check if notification already sent
                if not Notification.objects.filter(
                    task=task,
                    notification_type='task_reminder',
                    sent_at__gte=now - timedelta(minutes=10)
                ).exists():
                    Notification.objects.create(
                        user=task.event.user,
                        task=task,
                        event=task.event,
                        notification_type='task_reminder',
                        message=f'Reminder: Task "{task.title}" deadline is approaching at {task.deadline.strftime("%Y-%m-%d %H:%M")}'
                    )
                    notifications_sent += 1
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'Sent reminder for task: {task.title} to {task.event.user.username}'
                        )
                    )
        
        # Check overdue tasks
        overdue_tasks = Task.objects.filter(
            deadline__lt=now,
            status__in=['pending', 'in_progress']
        ).select_related('event', 'event__user')
        
        for task in overdue_tasks:
            # Check if notification already sent (send once per day)
            if not Notification.objects.filter(
                task=task,
                notification_type='task_overdue',
                sent_at__gte=now - timedelta(hours=24)
            ).exists():
                Notification.objects.create(
                    user=task.event.user,
                    task=task,
                    event=task.event,
                    notification_type='task_overdue',
                    message=f'Task "{task.title}" is overdue! Deadline was {task.deadline.strftime("%Y-%m-%d %H:%M")}'
                )
                notifications_sent += 1
                self.stdout.write(
                    self.style.WARNING(
                        f'Sent overdue notification for task: {task.title} to {task.event.user.username}'
                    )
                )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Processed notifications. Sent {notifications_sent} notification(s).'
            )
        )


