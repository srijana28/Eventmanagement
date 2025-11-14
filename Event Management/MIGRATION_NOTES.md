# Migration Notes

## Important: Database Migration Required

After adding user authentication, you need to run database migrations to add the `user` field to the Event model.

### Steps to Migrate:

1. **Create migrations:**
   ```bash
   python manage.py makemigrations
   ```

2. **Apply migrations:**
   ```bash
   python manage.py migrate
   ```

### If you have existing data:

If you already have events in your database, you'll need to handle the migration carefully. The migration will ask you to provide a default value for existing events.

**Option 1: Delete existing data** (recommended for development)
- Delete `db.sqlite3` file
- Run migrations again

**Option 2: Assign existing events to a user**
- During migration, choose option 1 to provide a user ID
- Provide the ID of a superuser or the user you want to assign events to

### After Migration:

The application will now:
- Require users to login before accessing the dashboard
- Show login page at root URL (`/`)
- Redirect to dashboard after successful login
- Show logout button in navbar for authenticated users
- Only show events created by the logged-in user

