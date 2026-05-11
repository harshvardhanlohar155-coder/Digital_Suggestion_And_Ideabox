# IdeaBox — Digital Suggestion & Idea Box
### A complete Django web application

---

## Table of Contents
1. [Project Overview](#project-overview)
2. [Project Structure](#project-structure)
3. [Step-by-Step Setup](#step-by-step-setup)
4. [Database Migrations](#database-migrations)
5. [Running the Project](#running-the-project)
6. [Creating Test Data](#creating-test-data)
7. [Using the Application](#using-the-application)
8. [Switching to MySQL](#switching-to-mysql)
9. [File Reference](#file-reference)

---

## Project Overview

IdeaBox replaces traditional physical suggestion boxes with a secure, trackable digital platform.

**Features:**
- User registration, login, logout (Django auth)
- Submit suggestions as logged-in user or anonymously
- Categories: Idea · Complaint · Feedback
- Status tracking: Pending → Reviewed → Approved / Rejected
- Custom admin dashboard (filter, search, reply)
- Django admin panel integration
- Responsive Bootstrap 5 UI

---

## Project Structure

```
suggestion_box/
├── manage.py
├── requirements.txt
├── db.sqlite3                   ← created after migrations
│
├── suggestion_box/              ← Django project package
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── suggestions/                 ← main app
│   ├── __init__.py
│   ├── apps.py
│   ├── models.py                ← UserProfile, Suggestion
│   ├── forms.py                 ← RegisterForm, SuggestionForm, AdminReplyForm
│   ├── views.py                 ← all view logic
│   ├── urls.py                  ← URL routing
│   ├── admin.py                 ← admin panel customization
│   └── fixtures/
│       └── sample_data.json     ← sample suggestions
│
├── templates/
│   ├── base.html                ← shared layout, navbar, footer
│   ├── registration/
│   │   ├── login.html
│   │   └── register.html
│   └── suggestions/
│       ├── home.html
│       ├── submit.html
│       ├── my_suggestions.html
│       ├── detail.html
│       ├── profile.html
│       ├── admin_dashboard.html
│       └── admin_reply.html
│
└── static/                      ← your custom CSS/JS/images (optional)
    ├── css/
    ├── js/
    └── img/
```

---

## Step-by-Step Setup

### 1. Prerequisites
- Python 3.10+ installed (`python --version`)
- pip installed (`pip --version`)

---

### 2. Create & Activate a Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` at the start of your terminal prompt.

---

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs Django 4.2.

---

### 4. Verify Django Installation

```bash
python -m django --version
# Should print: 4.2.x
```

---

## Database Migrations

Run these commands from the `suggestion_box/` directory (where `manage.py` lives):

```bash
# Step 1 — generate migration files from models.py
python manage.py makemigrations

# Step 2 — apply migrations to create database tables
python manage.py migrate
```

**Expected output:**
```
Applying suggestions.0001_initial... OK
```

---

## Running the Project

```bash
python manage.py runserver
```

Open your browser at: **http://127.0.0.1:8000/**

---

## Creating Test Data

### Option A — Load the sample fixture (3 anonymous suggestions)

```bash
python manage.py loaddata suggestions/fixtures/sample_data.json
```

### Option B — Create a superuser (admin account)

```bash
python manage.py createsuperuser
```

Fill in username, email, password when prompted.

Then visit:
- **Custom dashboard:** http://127.0.0.1:8000/dashboard/
- **Django admin:**     http://127.0.0.1:8000/admin/

### Option C — Create a regular test user via browser

1. Go to http://127.0.0.1:8000/register/
2. Fill in username / email / password
3. Submit suggestions, view "My Suggestions"

### Option D — Django shell (manual test data)

```bash
python manage.py shell
```

```python
from django.contrib.auth.models import User
from suggestions.models import Suggestion

# Create a test user
u = User.objects.create_user('testuser', 'test@example.com', 'password123')

# Create suggestions for that user
Suggestion.objects.create(
    user=u,
    title='Improve meeting room booking',
    description='The current process is confusing. A simple calendar widget would help.',
    category='idea',
    status='pending',
)
Suggestion.objects.create(
    user=u,
    title='WiFi drops in 3rd floor',
    description='Every afternoon the WiFi disconnects for about 10 minutes.',
    category='complaint',
    status='reviewed',
    admin_reply='Our IT team is investigating. A new access point will be installed next week.',
)

print("Done! Created 2 suggestions for testuser.")
exit()
```

---

## Using the Application

| URL | Description | Who |
|-----|-------------|-----|
| `/` | Home / landing page | Everyone |
| `/submit/` | Submit a suggestion | Everyone (anonymous OK) |
| `/register/` | Create an account | Guests |
| `/login/` | Sign in | Guests |
| `/logout/` | Sign out | Logged-in users |
| `/profile/` | View & edit profile | Logged-in users |
| `/my-suggestions/` | See your submissions | Logged-in users |
| `/suggestion/<id>/` | Detail + admin reply | Owner or staff |
| `/dashboard/` | Admin dashboard | Staff / superusers |
| `/dashboard/reply/<id>/` | Update status & reply | Staff / superusers |
| `/admin/` | Django admin panel | Superusers |

---

## Switching to MySQL

1. Install MySQL driver:
   ```bash
   pip install mysqlclient
   ```

2. Create a database in MySQL:
   ```sql
   CREATE DATABASE suggestion_box_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

3. Open `suggestion_box/settings.py` and replace the `DATABASES` block:
   ```python
   DATABASES = {
       'default': {
           'ENGINE':   'django.db.backends.mysql',
           'NAME':     'suggestion_box_db',
           'USER':     'your_mysql_user',
           'PASSWORD': 'your_mysql_password',
           'HOST':     'localhost',
           'PORT':     '3306',
       }
   }
   ```

4. Re-run migrations:
   ```bash
   python manage.py migrate
   ```

---

## File Reference (Quick Summary)

| File | Purpose |
|------|---------|
| `models.py` | `UserProfile` (extends User) + `Suggestion` (title, description, category, status, admin_reply) |
| `forms.py` | `RegisterForm`, `UserProfileForm`, `SuggestionForm`, `AdminReplyForm` |
| `views.py` | All view functions: home, register, login, logout, profile, submit, my_suggestions, admin_dashboard, admin_reply |
| `urls.py` | Maps URL paths to view functions |
| `admin.py` | Customises Django admin: bulk actions, filters, inline profile |
| `base.html` | Shared layout with navbar, flash messages, footer |
| `settings.py` | Django configuration (DB, apps, auth redirects, static files) |

---

## Troubleshooting

**`ModuleNotFoundError: No module named 'django'`**
→ Virtual environment is not active. Run `source venv/bin/activate` (Linux/Mac) or `venv\Scripts\activate` (Windows).

**`OperationalError: no such table`**
→ Forgot to run migrations. Run `python manage.py migrate`.

**`TemplateDoesNotExist`**
→ Check that `'DIRS': [BASE_DIR / 'templates']` is in `settings.py` under `TEMPLATES`.

**Can't access `/dashboard/`**
→ You need a staff account. Run `python manage.py createsuperuser` or set `is_staff=True` via Django admin.
