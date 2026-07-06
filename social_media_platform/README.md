# ConnectSphere — Django Social Media Platform

A full-featured social media platform built with Django, HTML, CSS, and vanilla JavaScript (AJAX).

## Features
- User Registration & Login
- User Profile pages (bio, avatar, stats)
- Create posts (text + optional image)
- Feed showing your posts + posts from people you follow
- Like / Unlike posts (AJAX, no page reload)
- Comment on posts (AJAX, no page reload)
- Follow / Unfollow users (AJAX, no page reload)
- Responsive, modern UI

## Tech Stack
- Backend: Django 5 (Python)
- Database: SQLite (default, zero config)
- Frontend: HTML5, CSS3, Vanilla JavaScript (fetch API)
- Image handling: Pillow

---

## Setup Instructions

### 1. Extract the project and open a terminal inside it
```bash
cd social_media_platform
```

### 2. Create and activate a virtual environment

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

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Apply database migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create a superuser (for /admin access)
```bash
python manage.py createsuperuser
```

### 6. Run the development server
```bash
python manage.py runserver
```

### 7. Open the app
Visit: **http://127.0.0.1:8000/**

Admin panel: **http://127.0.0.1:8000/admin/**

---

## How to use
1. Register a new account at `/register/`.
2. Log in at `/login/`.
3. Create posts directly from the Feed page.
4. Visit other users' profiles (via "Suggested Users" sidebar) and click **Follow**.
5. Once you follow someone, their posts appear in your Feed.
6. Click the heart icon to Like/Unlike a post.
7. Click the comment icon to expand comments and add your own.
8. Go to **Settings** to edit your bio and profile picture.

## Project Structure
```
social_media_platform/
├── manage.py
├── requirements.txt
├── social_media_platform/   # project settings/urls
├── core/                    # main app (models, views, urls, forms)
├── templates/                # HTML templates
├── static/                   # CSS + JS
└── media/                    # uploaded images (profile pics, post images)
```

## Notes
- `DEBUG = True` is set for local development. Set it to `False` and configure `ALLOWED_HOSTS` properly before deploying to production.
- Change `SECRET_KEY` in `settings.py` before deploying.
- A default avatar is included at `media/profile_pics/default.png` — new users automatically get this until they upload their own.
