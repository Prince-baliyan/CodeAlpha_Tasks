# Mini Social Media Platform

A Django-based social networking web application built to demonstrate full-stack web development with Django. The platform allows authenticated users to create posts, upload images, like and comment on posts, follow other users, and manage their profiles through a responsive dark-themed interface.

## Features

### Core Functionality
- **User Registration & Login** — Django's built-in authentication system handles account creation, login, and logout.
- **Password Reset** — Full Django password reset flow (request, email, confirm, complete). Reset emails are printed to the console during development.
- **User Profiles** — Each user has a profile with a username, profile picture, bio, and location.
- **Create Posts** — Authenticated users can create posts with text content and an optional image upload.
- **Image Previews** — Uploaded images are previewed in the browser before submission.
- **Feed / Home** — Displays all posts in reverse chronological order with author details, follow buttons, like/comment counts, and a horizontal people row.
- **Like / Unlike** — Users can toggle likes on any post. Duplicate likes are prevented by a unique database constraint.
- **Comments** — Users can open a comment modal, view existing comments, add new comments, and delete their own comments via AJAX.
- **Post Deletion** — Post owners can delete their own posts through a three-dot options menu.
- **Follow / Unfollow** — Users can follow or unfollow other users. Self-following is blocked.
- **Followers / Following Lists** — Profile statistics show follower and following counts. Clicking opens a popup listing the respective users with avatars.
- **Profile Editing** — Users can update their bio, location, and profile picture from their profile page.
- **People Row** — A horizontally scrollable row of all users on the home page for quick navigation.
- **Toast Notifications** — Feedback messages for copy-to-clipboard and social actions.
- **Responsive Dark Theme** — A modern, glassmorphism-inspired dark UI that adapts to mobile, tablet, and desktop screens.

## Technologies Used

- **Python** — Backend language
- **Django** — Web framework (MTV architecture)
- **HTML5** — Markup
- **CSS3** — Styling with custom properties and responsive breakpoints
- **JavaScript** — DOM manipulation and AJAX interactions
- **SQLite** — Default development database
- **Pillow (PIL)** — Image resizing and processing on upload
- **Django Authentication System** — User management and session handling
- **Django ORM** — Database queries and relationships
- **Fetch API** — AJAX requests for likes, comments, and follows

## Application Architecture

The project follows the Django MTV (Model-Template-View) pattern and is organized into three apps:

- **accounts** — Registration, login, logout, profile management, profile editing, password reset, image resizing helper, and shared JavaScript/CSS.
- **posts** — Feed, post creation, likes, comments, post deletion, follow/unfollow endpoints, and the home page template.
- **followers** — The `Follow` model that represents the user-to-user follow relationship.

All three apps are mounted at the root URL path. Protected views are wrapped with Django's `login_required` decorator.

## Project Structure

```
Mini Social Media Platform/
│
├── manage.py
│
├── mini_social_platform/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
│
├── accounts/
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   ├── urls.py
│   ├── admin.py
│   ├── templates/
│   │   ├── accounts/
│   │   │   ├── login.html
│   │   │   ├── register.html
│   │   │   ├── profile.html
│   │   │   ├── password_reset.html
│   │   │   ├── password_reset_done.html
│   │   │   ├── password_reset_confirm.html
│   │   │   └── password_reset_complete.html
│   │   └── registration/
│   │       ├── password_reset_email.html
│   │       └── password_reset_subject.txt
│   └── static/accounts/
│       ├── css/app.css
│       └── js/social-ui.js
│
├── posts/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── templates/posts/
│   │   ├── home.html
│   │   └── create_post.html
│   └── migrations/
│
├── followers/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── migrations/
│
├── media/
│   ├── post_images/
│   └── profile_pictures/
│
└── db.sqlite3
```

## Database Models

### Post (`posts/models.py`)
| Field | Type | Description |
|-------|------|-------------|
| `user` | ForeignKey → `User` | Author of the post |
| `content` | TextField | Text content of the post |
| `image` | ImageField | Optional uploaded image |
| `created_at` | DateTimeField | Auto-set on creation |

Posts are ordered by `-created_at` (newest first).

### Comment (`posts/models.py`)
| Field | Type | Description |
|-------|------|-------------|
| `post` | ForeignKey → `Post` | Parent post |
| `user` | ForeignKey → `User` | Comment author |
| `content` | TextField | Comment text |
| `created_at` | DateTimeField | Auto-set on creation |

Comments are ordered by `created_at` (oldest first).

### Like (`posts/models.py`)
| Field | Type | Description |
|-------|------|-------------|
| `post` | ForeignKey → `Post` | Liked post |
| `user` | ForeignKey → `User` | User who liked |

A `unique_together` constraint on `(post, user)` ensures one like per user per post.

### Follow (`followers/models.py`)
| Field | Type | Description |
|-------|------|-------------|
| `follower` | ForeignKey → `User` | User who is following |
| `following` | ForeignKey → `User` | User being followed |
| `created_at` | DateTimeField | Auto-set on creation |

A `unique_together` constraint on `(follower, following)` prevents duplicate follows.

### Profile (`accounts/models.py`)
| Field | Type | Description |
|-------|------|-------------|
| `user` | OneToOneField → `User` | Linked Django user |
| `profile_picture` | ImageField | Optional avatar image |
| `bio` | CharField (160) | Short biography |
| `location` | CharField (100) | User location |

## Authentication Flow

1. A new user submits the registration form.
2. Django creates a `User` instance.
3. A `Profile` instance is auto-created and linked to the user.
4. The user logs in with username and password.
5. Authenticated users are redirected to the home feed.
6. Protected views enforce `login_required`; unauthenticated visitors are sent to the login page.
7. Users can log out via the navigation menu.

## Post System

Authenticated users can create posts from the home feed or the dedicated post composer page. Each post may contain text content, an optional image, or both. The server validates that at least one of content or image is present.

Posts render with:
- Author avatar and username
- Follow button (for posts by other users)
- Optional post image
- Post content/description
- Like and Comment action buttons
- Like and comment counts
- Three-dot options menu (delete option visible only to the post owner)

### Image Processing

All uploaded images are processed through `_resize_uploaded_image()` in `accounts/views.py` using Pillow:

- Opens the uploaded image file
- Converts the image mode to RGB when necessary
- Resizes large images to a maximum of **1200×1200** pixels while preserving aspect ratio (LANCZOS resampling)
- Saves the processed image as JPEG at quality 90
- Returns a `SimpleUploadedFile` for Django to store

If resizing fails, the original image is used as a fallback.

## Like System

The like button submits a POST request to `posts:toggle_like`. The view checks for an existing `Like` record:
- If found, it is deleted (unlike).
- If not found, a new `Like` is created.

The view returns a `JsonResponse` with `liked` (boolean) and `like_count` (integer). JavaScript updates the heart icon, button state, and post count without reloading the page.

## Comment System

Comments are managed through a modal overlay on the home page:

1. User clicks the **Comment** button on a post.
2. The modal opens and is populated with existing comments from a hidden data block in the DOM.
3. User types a comment and submits.
4. An AJAX POST request is sent to `posts:add_comment`.
5. The server validates the content, creates the `Comment`, and returns the updated comments list plus the new comment count.
6. JavaScript updates the modal and the post's like/comment count badge.

Comment deletion works similarly:
- Only the comment owner sees the **Delete** button.
- Deleting submits an AJAX POST to `posts:delete_comment`.
- The server verifies ownership, removes the comment, and returns the refreshed data.

## Follow System

The follow button appears on every post authored by another user and on the home page people row. Submitting the follow form triggers an AJAX POST to `posts:users/<user_id>/follow/`.

The view:
- Blocks self-follow attempts with a 400 response.
- Creates or deletes a `Follow` record.
- Returns `{following, username, message}`.

JavaScript toggles the button between **Follow** and **Following** states and shows a toast notification.

### Followers vs. Following

- **Followers** — Users who follow the current user.
- **Following** — Users whom the current user follows.

Both lists are fetched server-side and rendered into modal popups on the profile page. Each popup displays the user's avatar (or a fallback initial), username, and an empty-state message when the list is empty.

## Followers / Following Popup

The profile page includes clickable **Followers** and **Following** statistics. Clicking either statistic opens a modal popup powered by `social-ui.js`:

- Opens/closes with click handlers
- Closes on backdrop click, close button, or the **Escape** key
- Adds a `social-modal-open` class to `document.body` while open
- Displays avatars, usernames, and empty-state placeholders

## Three-Dot Menu

Each post card includes a three-dot options button (`⋯`). The menu:

- Toggles open/closed on button click
- Closes when clicking outside the menu
- Closes when pressing the **Escape** key
- For the post owner, shows a **Delete Post** option
- For other users, shows a non-interactive "Post options" label
- Post deletion remains a standard Django POST request with CSRF protection and a browser confirmation dialog

## JavaScript Features

`accounts/static/accounts/js/social-ui.js` (1769 lines) handles all client-side interactions:

| Feature | Type | Details |
|---------|------|---------|
| Like / Unlike | AJAX | Intercepts `.like-form`, updates heart icon and counts |
| Follow / Unfollow | AJAX | Intercepts `.follow-form`, toggles button state and toast |
| Add Comment | AJAX | Intercepts `#modal-comment-form`, refreshes modal and badge |
| Delete Comment | AJAX | Intercepts `.comment-delete-form`, confirms, updates modal |
| Post Delete | Normal POST | Listener present; actual deletion handled by browser form submit |
| Three-dot menu | DOM | Open, close, outside click, Escape key |
| More menu | DOM | Open, close, outside click |
| Copy profile link | Clipboard API | `navigator.clipboard.writeText` with `execCommand` fallback |
| Profile editor | DOM | Open/cancel panel, scroll into view, focus target by ID |
| Image preview | FileReader | Reads selected file, displays preview, supports clear button |
| Comment modal | DOM | Open, close, backdrop click, Escape key |
| Followers / Following modals | DOM | Open, close, backdrop click, Escape key |
| Toast messages | DOM | Temporary notification display with auto-hide |
| Scroll preservation | UX | AJAX requests do not reload the page, keeping the user's scroll position unchanged |

## Scroll Position Preservation

Because likes, comments, and follow actions are performed via AJAX, the browser does not perform a full page reload. This preserves the user's scroll position on the feed, which is a meaningful UX improvement when interacting with posts that appear lower on the page.

## Important Django Concepts Demonstrated

- Django MTV architecture
- Models, Views, Templates
- URL routing with `include()` and namespaces
- Django ORM (`select_related`, `prefetch_related`)
- Database relationships (`ForeignKey`, `OneToOneField`)
- QuerySets and filtering
- `unique_together` constraints
- Authentication (`login_required`, `authenticate`, `login`, `logout`)
- Forms (`UserCreationForm`, `AuthenticationForm`, custom forms)
- CSRF protection (hidden inputs and AJAX headers)
- File uploads (image fields)
- Static files and media files
- Django messages framework
- Migrations

## Installation

### Prerequisites
- Python 3.x
- pip
- Git (optional)

### Steps

1. Clone or download the repository:
   ```bash
   git clone <repository-url>
   cd "Mini Social Media Platform"
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install django pillow
   ```

4. Apply migrations:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. (Optional) Create a Django superuser to access the admin interface:
   ```bash
   python manage.py createsuperuser
   ```

6. Run the development server:
   ```bash
   python manage.py runserver
   ```

7. Open your browser and navigate to:
   ```
   http://127.0.0.1:8000/
   ```

## Usage

1. Register a new account or log in with existing credentials.
2. From the home feed, create a post with text and/or an image.
3. Use the people row or post headers to follow other users.
4. Click the heart icon to like posts.
5. Click the comment bubble to open the comment modal, add comments, or delete your own.
6. Visit your profile to edit your bio, location, and profile picture.
7. Click **Followers** or **Following** on your profile to view the lists in popups.
8. Use the three-dot menu on your own posts to delete them.

## Testing Checklist

- [ ] User registration with valid and invalid data
- [ ] User login and logout
- [ ] Profile page displays correct post, follower, and following counts
- [ ] Profile editing updates bio, location, and profile picture
- [ ] Image upload preview works for posts and profile picture
- [ ] Creating a text-only post
- [ ] Creating an image post
- [ ] Creating a post with both text and image
- [ ] Like toggles on and off
- [ ] Unlike removes the like
- [ ] Adding a comment via the modal
- [ ] Comment appears in the modal immediately (AJAX)
- [ ] Deleting own comment removes it from the modal (AJAX)
- [ ] Attempting to delete another user's comment is blocked
- [ ] Deleting own post removes it from the feed
- [ ] Attempting to delete another user's post is blocked
- [ ] Follow button toggles to "Following"
- [ ] Unfollow button toggles back to "Follow"
- [ ] Self-follow attempt is blocked
- [ ] Followers popup shows correct users and avatars
- [ ] Following popup shows correct users and avatars
- [ ] Empty followers/following states display appropriate messages
- [ ] Three-dot menu opens and closes correctly
- [ ] Three-dot menu closes on outside click
- [ ] Three-dot menu closes on Escape key
- [ ] Scroll position remains stable after like, comment, and follow actions
- [ ] Profile link copy shows toast notification
- [ ] Responsive layout on mobile, tablet, and desktop

## Screenshots

> Add screenshots of the home feed, post creation, profile page, comment modal, and followers/following popups here.

## Future Improvements

- AJAX-based post creation and deletion to avoid page reloads
- Real-time notifications for likes, comments, and follows
- User search functionality
- Direct messaging between users
- Post sharing and saved posts
- Hashtag support
- Pagination / infinite scrolling for large feeds
- Post editing and comment editing
- User recommendations based on followed users
- Email verification and password reset email integration
- Deployment to a production server with proper media and static file handling

## Learning Outcomes

Building this project strengthened understanding of:

- Django web development and the MTV pattern
- Database design with relational models and constraints
- CRUD operations through Django views
- User authentication and session management
- ForeignKey and OneToOneField relationships
- QuerySet optimization with `select_related` and `prefetch_related`
- Frontend/backend integration using Django templates
- AJAX interactions with the Fetch API and Django `JsonResponse`
- JavaScript DOM manipulation and event delegation
- File upload handling and image processing with Pillow
- Responsive CSS with custom properties and media queries
- Django migrations and database schema management
- Git/GitHub project management for portfolio presentation

## Author

Built as a portfolio project demonstrating Django full-stack development skills.

## License

This project is provided as-is for educational and portfolio purposes.
