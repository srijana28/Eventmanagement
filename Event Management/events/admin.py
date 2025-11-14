from django.contrib import admin
from .models import Event, Task, Notification


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'start_date', 'end_date', 'reminder_minutes_before', 'reminder_sent', 'created_at')
    list_filter = ('start_date', 'created_at', 'user', 'reminder_sent')
    search_fields = ('title', 'description', 'user__username')
    list_select_related = ('user',)


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'event', 'priority', 'status', 'deadline')
    list_filter = ('priority', 'status', 'deadline')
    search_fields = ('title', 'description')


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'notification_type', 'event', 'sent_at', 'read')
    list_filter = ('notification_type', 'read', 'sent_at')
    search_fields = ('user__username', 'message')
    readonly_fields = ('sent_at',)

