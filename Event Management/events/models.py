from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth.models import User


class Event(models.Model):
    REMINDER_CHOICES = [
        (0, 'At event time'),
        (15, '15 minutes before'),
        (30, '30 minutes before'),
        (60, '1 hour before'),
        (120, '2 hours before'),
        (1440, '1 day before'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='events')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    reminder_minutes_before = models.IntegerField(
        default=15,
        choices=REMINDER_CHOICES,
        help_text="When to send reminder before event starts"
    )
    reminder_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['start_date']

    def __str__(self):
        return self.title

    def get_progress_percentage(self):
        """Calculate overall progress of the event based on tasks."""
        tasks = self.task_set.all()
        if not tasks:
            return 0
        completed = tasks.filter(status='completed').count()
        return int((completed / tasks.count()) * 100)
    
    def get_progress_details(self):
        """Get detailed progress information."""
        tasks = self.task_set.all()
        total = tasks.count()
        if total == 0:
            return {
                'total': 0,
                'completed': 0,
                'pending': 0,
                'in_progress': 0,
                'overdue': 0,
                'percentage': 0
            }
        
        return {
            'total': total,
            'completed': tasks.filter(status='completed').count(),
            'pending': tasks.filter(status='pending').count(),
            'in_progress': tasks.filter(status='in_progress').count(),
            'overdue': len([t for t in tasks if t.is_overdue]),
            'percentage': self.get_progress_percentage()
        }

    @property
    def is_past(self):
        """Check if event is in the past."""
        return timezone.now() > self.end_date

    @property
    def is_upcoming(self):
        """Check if event is upcoming."""
        return timezone.now() < self.start_date
    
    @property
    def reminder_datetime(self):
        """Calculate when reminder should be sent."""
        from datetime import timedelta
        return self.start_date - timedelta(minutes=self.reminder_minutes_before)
    
    def should_send_reminder(self):
        """Check if reminder should be sent now."""
        if self.reminder_sent:
            return False
        now = timezone.now()
        reminder_time = self.reminder_datetime
        # Send reminder within 1 minute of the reminder time
        return abs((now - reminder_time).total_seconds()) <= 60 and now >= reminder_time
    
    def mark_reminder_sent(self):
        """Mark reminder as sent."""
        self.reminder_sent = True
        self.save(update_fields=['reminder_sent'])
    
    def get_reminder_minutes_before_display(self):
        """Get human-readable reminder time."""
        for value, display in self.REMINDER_CHOICES:
            if value == self.reminder_minutes_before:
                return display.lower()
        return f"{self.reminder_minutes_before} minutes"
    
    def mark_incomplete_tasks_pending(self):
        """Mark all incomplete tasks as pending after event ends."""
        if self.is_past:
            incomplete_tasks = self.task_set.exclude(status='completed')
            incomplete_tasks.update(status='pending')


class Task(models.Model):
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending')
    deadline = models.DateTimeField()
    reminder_date = models.DateTimeField(null=True, blank=True, help_text="Optional reminder before deadline")
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    order = models.IntegerField(default=0, help_text="Order for sorting tasks")

    class Meta:
        ordering = ['order', 'deadline']

    def __str__(self):
        return f"{self.title} - {self.event.title}"

    @property
    def is_overdue(self):
        """Check if task is past its deadline and not completed."""
        return self.deadline < timezone.now() and self.status != 'completed'

    @property
    def is_due_soon(self):
        """Check if task is due within 24 hours."""
        if self.status == 'completed':
            return False
        time_until_deadline = self.deadline - timezone.now()
        return 0 < time_until_deadline.total_seconds() <= 86400  # 24 hours

    @property
    def days_until_deadline(self):
        """Calculate days until deadline."""
        delta = self.deadline - timezone.now()
        return delta.days

    def mark_completed(self):
        """Mark task as completed."""
        self.status = 'completed'
        self.completed_at = timezone.now()
        self.save()

    def get_priority_color(self):
        """Return color code for priority."""
        colors = {
            'low': '#4CAF50',
            'medium': '#2196F3',
            'high': '#FF9800',
            'urgent': '#F44336',
        }
        return colors.get(self.priority, '#757575')


class Notification(models.Model):
    """Track sent notifications and reminders."""
    TYPE_CHOICES = [
        ('event_reminder', 'Event Reminder'),
        ('task_reminder', 'Task Reminder'),
        ('event_ended', 'Event Ended'),
        ('task_overdue', 'Task Overdue'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    event = models.ForeignKey(Event, on_delete=models.CASCADE, null=True, blank=True)
    task = models.ForeignKey(Task, on_delete=models.CASCADE, null=True, blank=True)
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
    read = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-sent_at']
    
    def __str__(self):
        return f"{self.notification_type} - {self.user.username}"
