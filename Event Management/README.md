# Event Management System

A complete Django-based event planning checklist application that helps users organize their events by creating tasks, assigning deadlines, setting priorities, and tracking progress.

## Features

- ✅ **User Authentication**: Secure registration and login system
- ✅ **User Isolation**: Each user can only see and manage their own events
- ✅ **Event Management**: Create, edit, and delete events with start and end dates
- ✅ **Task Management**: Create tasks for each event with descriptions
- ✅ **Priority System**: Set task priorities (Low, Medium, High, Urgent) with color-coded badges
- ✅ **Deadline Tracking**: Assign deadlines to tasks with visual indicators for overdue and due-soon tasks
- ✅ **Progress Tracking**: Automatic progress calculation based on completed tasks
- ✅ **Reminders**: Set optional reminder dates for tasks
- ✅ **Status Management**: Track task status (Pending, In Progress, Completed, Cancelled)
- ✅ **Dashboard**: Overview with statistics and upcoming deadlines
- ✅ **Modern UI**: Beautiful, responsive design with smooth animations

## Requirements

- Python 3.8 or higher
- Django 4.2 or higher

## Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd "Event Management"
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create a superuser (optional, for admin access):**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server:**
   ```bash
   python manage.py runserver
   ```

7. **Access the application:**
   - Open your browser and go to: `http://127.0.0.1:8000/`
   - Admin panel: `http://127.0.0.1:8000/admin/`

## Usage

### Getting Started

1. **Register a New Account**
   - Go to the registration page
   - Enter your desired username
   - Create a password and confirm it
   - Click "Register"

2. **Login**
   - Enter your username and password
   - Click "Login"
   - You'll be redirected to your dashboard

3. **Logout**
   - Click the "Logout" button in the navigation bar
   - You'll be returned to the login page

### Creating an Event

1. Click on "New Event" in the navigation bar
2. Fill in the event details:
   - Title (required)
   - Description (optional)
   - Start Date & Time (required)
   - End Date & Time (required)
3. Click "Create Event"

### Adding Tasks

1. Navigate to an event's detail page
2. Click "Add Task"
3. Fill in task details:
   - Title (required)
   - Description (optional)
   - Priority: Low, Medium, High, or Urgent
   - Deadline (required)
   - Reminder (optional)
4. Click "Create Task"

### Managing Tasks

- **Mark as Complete**: Check the checkbox next to a task
- **Edit Task**: Click the edit icon (pencil) on a task card
- **Delete Task**: Click the delete icon (trash) on a task card
- **Filter by Priority**: Use the filter buttons on the event detail page

### Task Priority Colors

- 🔴 **Urgent**: Red - Highest priority
- 🟠 **High**: Orange - Important
- 🔵 **Medium**: Blue - Normal priority
- 🟢 **Low**: Green - Low priority

### Task Status Indicators

- Tasks past their deadline are marked in red with "Overdue!" badge
- Tasks due within 24 hours show "Due Soon!" badge
- Completed tasks are visually grayed out

## Project Structure

```
Event Management/
├── event_management/          # Django project settings
│   ├── settings.py           # Project configuration
│   ├── urls.py               # Main URL routing
│   └── wsgi.py               # WSGI configuration
├── events/                   # Main application
│   ├── models.py             # Event and Task models
│   ├── views.py              # View functions
│   ├── urls.py               # App URL routing
│   ├── admin.py              # Admin configuration
│   └── templates/            # HTML templates
│       └── events/
│           ├── base.html
│           ├── dashboard.html
│           ├── event_list.html
│           ├── event_detail.html
│           └── ...
├── static/                   # Static files
│   ├── css/
│   │   └── style.css         # Main stylesheet
│   └── js/
│       └── main.js           # JavaScript functionality
├── manage.py                 # Django management script
└── requirements.txt          # Python dependencies
```

## Features in Detail

### Dashboard

The dashboard provides a comprehensive overview:
- Statistics cards showing total events, tasks, completed tasks, and overdue tasks
- Upcoming deadlines sorted by date
- Recent events with progress indicators

### Event List

Events are categorized:
- **Upcoming Events**: Events that haven't started yet
- **Ongoing Events**: Events currently in progress
- **Past Events**: Completed events

### Event Detail

Each event page shows:
- Event information (dates, description)
- Progress bar showing completion percentage
- All tasks with filtering options
- Alerts for overdue and due-soon tasks

## Development

### Running Tests

```bash
python manage.py test
```

### Admin Interface

Access the Django admin at `/admin/` to manage events and tasks through the admin interface.

## Technologies Used

- **Backend**: Django 4.2
- **Database**: SQLite (default, can be changed in settings.py)
- **Frontend**: HTML5, CSS3, JavaScript
- **Styling**: Custom CSS with modern design principles
- **Icons**: Font Awesome 6.4.0
- **Fonts**: Google Fonts (Poppins)

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## License

This project is open source and available for educational purposes.

## Support

For issues or questions, please check the Django documentation or create an issue in the project repository.

