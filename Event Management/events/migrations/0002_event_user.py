# Generated migration
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


def assign_events_to_users(apps, schema_editor):
    """Assign existing events to the first user if available."""
    Event = apps.get_model('events', 'Event')
    User = apps.get_model(settings.AUTH_USER_MODEL)
    
    # Get the first user (or superuser if available)
    try:
        user = User.objects.filter(is_superuser=True).first()
        if not user:
            user = User.objects.first()
        
        if user:
            # Assign all events without a user to this user
            Event.objects.filter(user__isnull=True).update(user=user)
    except Exception:
        # If no users exist or other error, delete orphaned events
        Event.objects.filter(user__isnull=True).delete()


def reverse_assign(apps, schema_editor):
    """Reverse migration - nothing to do."""
    pass


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('events', '0001_initial'),
    ]

    operations = [
        # Step 1: Add user field as nullable
        migrations.AddField(
            model_name='event',
            name='user',
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='events',
                to=settings.AUTH_USER_MODEL
            ),
        ),
        # Step 2: Assign existing events to users
        migrations.RunPython(assign_events_to_users, reverse_assign),
        # Step 3: Make user field non-nullable
        migrations.AlterField(
            model_name='event',
            name='user',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='events',
                to=settings.AUTH_USER_MODEL
            ),
        ),
    ]

