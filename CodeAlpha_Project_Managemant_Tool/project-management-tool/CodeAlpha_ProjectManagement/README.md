# CodeAlpha Collaborative Project Management Tool

## Project Overview

CodeAlpha Collaborative Project Management Tool is a web-based Kanban-style project management application built with Django and vanilla frontend technologies. It enables teams to create projects, manage tasks through a visual Kanban board, collaborate via comments, and stay updated through notifications.

## Features

- **User Registration & Login** — Secure session-based authentication
- **Dashboard** — Overview of projects, tasks, and notifications with real-time counts
- **Project Management** — Create, view, update, and delete projects
- **Project Members** — Add and remove project members; owners manage membership
- **Kanban Board** — Visual task board with three statuses: To Do, In Progress, Completed
- **Task Management** — Create, edit, delete, assign, and track tasks with due dates and priorities
- **Comments** — Discuss tasks with threaded comments; users can delete their own comments
- **Notifications** — Stay informed about task assignments, updates, and new comments
- **Real-time Updates** — Live task status changes and notifications via Django Channels/WebSockets
- **Responsive UI** — Works on desktop, laptop, tablet, and mobile devices

## Technology Stack

- Python
- Django
- SQLite
- Django ORM
- HTML5
- CSS3
- Vanilla JavaScript
- Django Channels
- WebSockets

## Project Structure

```
CodeAlpha_ProjectManagement/
├── manage.py
├── db.sqlite3
├── requirements.txt
├── accounts/
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── migrations/
├── projects/
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── migrations/
├── tasks/
│   ├── admin.py
│   ├── apps.py
│   ├── consumers.py
│   ├── forms.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── migrations/
├── comments/
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── migrations/
├── notifications/
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── migrations/
├── core/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   ├── wsgi.py
│   └── routing.py
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── main.js
└── templates/
    ├── base.html
    ├── accounts/
    │   ├── dashboard.html
    │   ├── login.html
    │   └── register.html
    ├── projects/
    │   ├── project_list.html
    │   ├── project_detail.html
    │   ├── project_form.html
    │   └── project_confirm_delete.html
    ├── tasks/
    │   ├── kanban.html
    │   ├── task_form.html
    │   ├── task_detail.html
    │   └── task_confirm_delete.html
    ├── comments/
    │   └── comment_confirm_delete.html
    └── notifications/
        └── notification_list.html
```

## Database Models

- **User** (Django built-in) — Authentication and profile data
- **Project** — Name, description, creation date, owner
- **ProjectMember** — Links users to projects with roles (owner/member)
- **Task** — Title, description, status, priority, assignment, due date, project relation
- **Comment** — Content, author, timestamp, linked to task
- **Notification** — Message, recipient, read status, timestamp

## Main Application Pages

- `/accounts/login/` — Login
- `/accounts/register/` — Register
- `/accounts/dashboard/` — Dashboard (protected)
- `/projects/` — Project list (protected)
- `/projects/create/` — Create project (protected)
- `/projects/<id>/` — Project detail (protected)
- `/projects/<id>/edit/` — Edit project (protected, owner only)
- `/projects/<id>/delete/` — Delete project (protected, owner only)
- `/projects/<id>/members/add/` — Add member (protected, owner only)
- `/tasks/projects/<id>/kanban/` — Kanban board (protected)
- `/tasks/projects/<id>/tasks/create/` — Create task (protected)
- `/tasks/<id>/` — Task detail (protected)
- `/tasks/<id>/edit/` — Edit task (protected)
- `/tasks/<id>/delete/` — Delete task (protected, owner only)
- `/tasks/<id>/update-status/` — Update task status via AJAX (protected)
- `/tasks/<id>/comments/add/` — Add comment (protected)
- `/notifications/` — Notification list (protected)
- `/notifications/<id>/read/` — Mark notification as read (protected)

## Installation

1. Clone or download the project.
2. Open a terminal in the project directory:
   ```
   cd D:\project_managemant_tool\project-management-tool\CodeAlpha_ProjectManagement
   ```
3. Create and activate a virtual environment:
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
4. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
5. Apply migrations:
   ```
   python manage.py migrate
   ```
6. (Optional) Create a superuser for Django admin:
   ```
   python manage.py createsuperuser
   ```

## Running the Project

Start the Django development server:

```
python manage.py runserver
```

Open your browser and navigate to:

```
http://127.0.0.1:8000/
```

## Authentication

- **Registration** — New users can create an account at `/accounts/register/`
- **Login** — Authenticated users log in at `/accounts/login/`
- **Logout** — Users can log out from the navbar
- **Protected Routes** — Dashboard, projects, tasks, comments, and notifications require login

## Project Management

- **Create Project** — Click "Create New Project" from the dashboard or projects page
- **Project Owner** — The user who creates a project automatically becomes the owner
- **Members** — Owners can add members by username; members can view and interact with the project
- **Remove Members** — Owners can remove members from the project detail page

## Kanban Board

Each project board contains exactly three columns:

1. **To Do**
2. **In Progress**
3. **Completed**

Tasks can be dragged between columns. Status changes are saved via AJAX and broadcast in real-time to all connected users via WebSocket.

## Task Management

- **Create Task** — From the Kanban board, click "Add Task"
- **Edit Task** — Update title, description, status, priority, assignee, and due date
- **Delete Task** — Owners can delete tasks
- **Assign Task** — Assign tasks to any project member
- **Due Dates** — Set deadlines using the datetime picker
- **Priority** — Low, Medium, High, Urgent

## Comments

- **Add Comment** — Open any task and use the comment form
- **View Comments** — All comments are displayed with author name and timestamp
- **Delete Comment** — Users can delete their own comments; other users' comments cannot be deleted without permission

## Notifications

Notifications are generated automatically for:
- Task assignment
- New comments on tasks you are involved with
- Updates to tasks assigned to you

Users can view all notifications and mark them as read from the notifications page.

## Real-Time Features

The application uses Django Channels and WebSockets for real-time updates:
- **Task Movement** — When a task is moved on the Kanban board, all connected users see the update instantly
- **Comments** — New comments appear in real-time for users viewing the same task
- **Notifications** — New notifications appear instantly without page refresh

If WebSocket functionality is unavailable, the application continues to work normally over HTTP.

## Security

- Django authentication with session-based login
- CSRF protection on all forms
- Protected routes using `login_required` decorators
- Project membership checks before accessing projects and tasks
- Permission checks for owner-only actions (edit project, delete project, delete task, manage members)
- Comment deletion restricted to comment authors or authorized users
- Form validation on all inputs

## Testing / Verification

The following has been verified:
- `python manage.py check` passes with no issues
- Server starts successfully on `http://127.0.0.1:8000/`
- Login and registration pages load correctly
- Dashboard displays after login
- Project creation and listing work
- Kanban board renders with three columns
- Task creation, editing, and deletion work
- Comments can be added to tasks
- Notifications page loads
- Static files (CSS, JS) are served correctly

## Future Improvements

- Email notifications
- Task labels/tags
- Advanced search and filtering
- File attachments on tasks and comments
- Activity log / audit trail
