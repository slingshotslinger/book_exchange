# Community Library & Book Exchange Hub (`book_exchange`)

Full-stack Django application for a postgraduate housing complex peer-to-peer Academic Book & Study Resource Exchange Hub.

## Features
- **Authentication & Avatar Management**: Resident signup, login, logout, and profile editing with JPG/PNG/WEBP avatar validation (extension, Pillow integrity check, 2 MB max size).
- **Book Catalog CRUD with Ownership Checks**: Create, view, edit, update availability (`Available`, `Reserved`, `Borrowed`), and delete book listings via Django ORM. Strictly enforces owner-only edit/delete permissions (HTTP 403 for non-owners).
- **ISBN & Bounds Validation**: Client-side JS and server-side Django form/model validation for ISBN-10/ISBN-13 check digits, edition/copy count limits (1–50), and borrow/return date logic.
- **Pagination**: 5 records per page with Previous/Next, page numbers, and invalid/out-of-range page handling.
- **Render Ready**: Configured with `gunicorn`, `whitenoise`, `dj-database-url`, `render.yaml`, `build.sh`, and Cloudinary media storage with local `MEDIA_ROOT` fallback.

## Local Setup
```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Render Deployment
- Build Command: `./build.sh`
- Start Command: `gunicorn book_exchange.wsgi:application`
- Environment Variables: `SECRET_KEY`, `DEBUG=False`, `DATABASE_URL`, `CLOUDINARY_URL` (for persistent avatars).
