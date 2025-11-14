from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from datetime import timedelta
from .models import Event, Task, Notification


def register_view(request):
    """User registration view."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created successfully for {username}!')
            login(request, user)
            return redirect('dashboard')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = UserCreationForm()
    
    return render(request, 'events/register.html', {'form': form})


def login_view(request):
    """User login view."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {username}!')
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'events/login.html')


def logout_view(request):
    """User logout view that redirects to login page."""
    logout(request)
    messages.success(request, 'You have been successfully logged out.')
    return redirect('login')


@login_required
def event_list(request):
    """Display all events."""
    events = Event.objects.filter(user=request.user)
    
    # Get upcoming, ongoing, and past events
    now = timezone.now()
    soon = now + timedelta(hours=24)
    upcoming_events = events.filter(start_date__gt=now)
    ongoing_events = events.filter(start_date__lte=now, end_date__gte=now)
    past_events = events.filter(end_date__lt=now)
    
    # Events that have at least one high/urgent task due within 24 hours
    priority_due_soon_events = events.filter(
        task__priority__in=['high', 'urgent'],
        task__status__in=['pending', 'in_progress'],
        task__deadline__gt=now,
        task__deadline__lte=soon,
    ).distinct()
    
    context = {
        'upcoming_events': upcoming_events,
        'ongoing_events': ongoing_events,
        'past_events': past_events,
        'priority_due_soon_events': priority_due_soon_events,
    }
    return render(request, 'events/event_list.html', context)


@login_required
def event_detail(request, event_id):
    """Display event details with its tasks."""
    event = get_object_or_404(Event, id=event_id, user=request.user)
    tasks = event.task_set.all()
    
    # Get tasks by priority
    urgent_tasks = tasks.filter(priority='urgent', status__in=['pending', 'in_progress'])
    high_tasks = tasks.filter(priority='high', status__in=['pending', 'in_progress'])
    medium_tasks = tasks.filter(priority='medium', status__in=['pending', 'in_progress'])
    low_tasks = tasks.filter(priority='low', status__in=['pending', 'in_progress'])
    
    # Get overdue tasks
    overdue_tasks = [task for task in tasks if task.is_overdue]
    due_soon_tasks = [task for task in tasks if task.is_due_soon and not task.is_overdue]
    
    # Get progress details
    progress_details = event.get_progress_details()
    
    context = {
        'event': event,
        'tasks': tasks,
        'urgent_tasks': urgent_tasks,
        'high_tasks': high_tasks,
        'medium_tasks': medium_tasks,
        'low_tasks': low_tasks,
        'overdue_tasks': overdue_tasks,
        'due_soon_tasks': due_soon_tasks,
        'progress': event.get_progress_percentage(),
        'progress_details': progress_details,
    }
    return render(request, 'events/event_detail.html', context)


@login_required
def event_create(request):
    """Create a new event."""
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description', '')
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        reminder_minutes_before = int(request.POST.get('reminder_minutes_before', 15))
        
        if title and start_date and end_date:
            event = Event.objects.create(
                user=request.user,
                title=title,
                description=description,
                start_date=start_date,
                end_date=end_date,
                reminder_minutes_before=reminder_minutes_before
            )
            messages.success(request, f'Event "{event.title}" created successfully!')
            return redirect('event_detail', event_id=event.id)
        else:
            messages.error(request, 'Please fill in all required fields.')
    
    return render(request, 'events/event_form.html', {'form_type': 'create'})


@login_required
def event_edit(request, event_id):
    """Edit an existing event."""
    event = get_object_or_404(Event, id=event_id, user=request.user)
    
    if request.method == 'POST':
        event.title = request.POST.get('title')
        event.description = request.POST.get('description', '')
        event.start_date = request.POST.get('start_date')
        event.end_date = request.POST.get('end_date')
        reminder_minutes_before = int(request.POST.get('reminder_minutes_before', 15))
        event.reminder_minutes_before = reminder_minutes_before
        event.save()
        
        messages.success(request, f'Event "{event.title}" updated successfully!')
        return redirect('event_detail', event_id=event.id)
    
    return render(request, 'events/event_form.html', {'event': event, 'form_type': 'edit'})


@login_required
def event_delete(request, event_id):
    """Delete an event."""
    event = get_object_or_404(Event, id=event_id, user=request.user)
    
    if request.method == 'POST':
        event_title = event.title
        event.delete()
        messages.success(request, f'Event "{event_title}" deleted successfully!')
        return redirect('event_list')
    
    return render(request, 'events/event_confirm_delete.html', {'event': event})


@login_required
def task_create(request, event_id):
    """Create a new task for an event."""
    event = get_object_or_404(Event, id=event_id, user=request.user)
    
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description', '')
        priority = request.POST.get('priority', 'medium')
        deadline = request.POST.get('deadline')
        reminder_date = request.POST.get('reminder_date') or None
        
        if title and deadline:
            task = Task.objects.create(
                event=event,
                title=title,
                description=description,
                priority=priority,
                deadline=deadline,
                reminder_date=reminder_date
            )
            messages.success(request, f'Task "{task.title}" created successfully!')
            return redirect('event_detail', event_id=event.id)
        else:
            messages.error(request, 'Please fill in all required fields.')
    
    return render(request, 'events/task_form.html', {'event': event, 'form_type': 'create'})


@login_required
def task_edit(request, task_id):
    """Edit an existing task."""
    task = get_object_or_404(Task, id=task_id)
    if task.event.user != request.user:
        messages.error(request, 'You do not have permission to edit this task.')
        return redirect('event_list')
    
    if request.method == 'POST':
        task.title = request.POST.get('title')
        task.description = request.POST.get('description', '')
        task.priority = request.POST.get('priority', 'medium')
        task.status = request.POST.get('status', 'pending')
        task.deadline = request.POST.get('deadline')
        task.reminder_date = request.POST.get('reminder_date') or None
        task.save()
        
        messages.success(request, f'Task "{task.title}" updated successfully!')
        return redirect('event_detail', event_id=task.event.id)
    
    return render(request, 'events/task_form.html', {'task': task, 'event': task.event, 'form_type': 'edit'})


@login_required
def task_delete(request, task_id):
    """Delete a task."""
    task = get_object_or_404(Task, id=task_id)
    if task.event.user != request.user:
        messages.error(request, 'You do not have permission to delete this task.')
        return redirect('event_list')
    event_id = task.event.id
    
    if request.method == 'POST':
        task_title = task.title
        task.delete()
        messages.success(request, f'Task "{task_title}" deleted successfully!')
        return redirect('event_detail', event_id=event_id)
    
    return render(request, 'events/task_confirm_delete.html', {'task': task})


@login_required
@require_POST
def task_toggle_status(request, task_id):
    """Toggle task completion status."""
    task = get_object_or_404(Task, id=task_id)
    if task.event.user != request.user:
        return JsonResponse({'error': 'Permission denied'}, status=403)
    
    if task.status == 'completed':
        task.status = 'pending'
        task.completed_at = None
    else:
        task.mark_completed()
    
    task.save()
    
    return JsonResponse({
        'status': task.status,
        'completed': task.status == 'completed'
    })


@login_required
def dashboard(request):
    """Dashboard view showing overview of all events and tasks."""
    # Check and process notifications
    check_and_process_notifications(request.user)
    
    events = Event.objects.filter(user=request.user)
    # Get all tasks from user's events
    event_ids = events.values_list('id', flat=True)
    all_tasks = Task.objects.filter(event_id__in=event_ids)
    
    # Statistics
    total_events = events.count()
    total_tasks = all_tasks.count()
    completed_tasks = all_tasks.filter(status='completed').count()
    pending_tasks = all_tasks.filter(status__in=['pending', 'in_progress']).count()
    overdue_tasks_count = len([t for t in all_tasks if t.is_overdue])
    
    # Recent events
    recent_events = events.order_by('-created_at')[:5]
    
    # Upcoming deadlines
    upcoming_tasks = sorted(
        [t for t in all_tasks.filter(status__in=['pending', 'in_progress']) if not t.is_overdue],
        key=lambda x: x.deadline
    )[:10]
    
    # Get unread notifications
    unread_notifications = Notification.objects.filter(
        user=request.user,
        read=False
    ).order_by('-sent_at')[:10]
    
    context = {
        'total_events': total_events,
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'pending_tasks': pending_tasks,
        'overdue_tasks_count': overdue_tasks_count,
        'recent_events': recent_events,
        'upcoming_tasks': upcoming_tasks,
        'events': events,
        'notifications': unread_notifications,
    }
    
    return render(request, 'events/dashboard.html', context)


def check_and_process_notifications(user):
    """Helper function to check and process notifications for a user."""
    now = timezone.now()
    
    # Check event reminders
    upcoming_events = Event.objects.filter(
        user=user,
        start_date__gt=now,
        reminder_sent=False
    )
    
    for event in upcoming_events:
        if event.should_send_reminder():
            Notification.objects.create(
                user=user,
                event=event,
                notification_type='event_reminder',
                message=f'Reminder: Your event "{event.title}" starts {event.get_reminder_minutes_before_display()} at {event.start_date.strftime("%Y-%m-%d %H:%M")}'
            )
            event.mark_reminder_sent()
    
    # Check for events that just ended
    recent_ended_events = Event.objects.filter(
        user=user,
        end_date__lte=now,
        end_date__gte=now - timedelta(minutes=5)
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
                user=user,
                event=event,
                notification_type='event_ended',
                message=f'Your event "{event.title}" has ended. {incomplete_count} task(s) marked as pending.'
            )


@login_required
def mark_notification_read(request, notification_id):
    """Mark a notification as read."""
    notification = get_object_or_404(Notification, id=notification_id, user=request.user)
    notification.read = True
    notification.save()
    return JsonResponse({'success': True})


@csrf_exempt
def check_notifications_endpoint(request):
    """Endpoint to check notifications (can be called periodically)."""
    from django.contrib.auth.models import User
    
    if request.method == 'POST':
        # Process notifications for all users
        users = User.objects.all()
        for user in users:
            check_and_process_notifications(user)
        return JsonResponse({'status': 'success', 'message': 'Notifications checked'})
    
    return JsonResponse({'status': 'error', 'message': 'POST required'})

