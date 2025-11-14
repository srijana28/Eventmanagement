# Quick Start Guide

## Getting Started in 5 Minutes

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Set Up Database
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 3: Run the Server
```bash
python manage.py runserver
```

### Step 4: Open in Browser
Navigate to: http://127.0.0.1:8000/

## Using Windows Setup Script

If you're on Windows, simply run:
```bash
setup.bat
```

This will automatically:
- Create a virtual environment
- Install all dependencies
- Set up the database
- Get you ready to run the server

## First Steps After Launch

1. **Create Your First Event**
   - Click "New Event" in the navigation bar
   - Fill in event details (title, dates, description)
   - Click "Create Event"

2. **Add Tasks to Your Event**
   - Navigate to your event's detail page
   - Click "Add Task"
   - Fill in task details:
     - Title (required)
     - Priority (Low, Medium, High, Urgent)
     - Deadline (required)
     - Reminder (optional)
   - Click "Create Task"

3. **Manage Your Tasks**
   - Check off tasks when completed
   - Edit tasks using the edit icon
   - Delete tasks using the delete icon
   - Filter tasks by priority using the filter buttons

4. **Monitor Progress**
   - View your dashboard for an overview
   - Check event progress bars
   - See overdue and due-soon alerts

## Features Overview

- ✅ **Dashboard**: Overview of all events and tasks
- ✅ **Event Management**: Create, edit, delete events
- ✅ **Task Management**: Full CRUD operations for tasks
- ✅ **Priority System**: Color-coded priority levels
- ✅ **Deadline Tracking**: Visual indicators for deadlines
- ✅ **Progress Tracking**: Automatic progress calculation
- ✅ **Responsive Design**: Works on desktop and mobile

## Tips

- **Priority Colors**: Urgent (Red), High (Orange), Medium (Blue), Low (Green)
- **Overdue Tasks**: Automatically marked in red
- **Due Soon**: Tasks due within 24 hours are highlighted
- **Progress**: Automatically calculated based on completed tasks

Enjoy organizing your events! 🎉

