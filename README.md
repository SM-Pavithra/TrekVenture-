# TrekVenture — Trekking Management Application

A Flask + Jinja2 + SQLite + Bootstrap web app for managing treks, trek staff,
and trekkers, with role-based dashboards for Admin, Trek Staff, and Users.

## Setup
### 1. Create a virtual environment
### 2. Activate the environment (Windows)
### 3. Install dependencies
### 4. Run the application
```bash
python -m venv venv

venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS/Linux

pip install -r requirements.txt

python app.py
```
#### Open your browser and visit:
Visit http://127.0.0.1:5000

The database (`trekking.db`) and a default admin account are created
automatically on first run:

- **Admin:** `admin@trekventure.com` / `Admin@123`

## Optional: load demo data

To populate a few sample treks, a staff member, and a trekker so the app
doesn't look empty during a demo:

```bash
python seed_demo.py
```

This adds:
- Admin: `admin@trekventure.com` / `Admin@123`
- Staff (approved): `guide.raj@trekventure.com` / `Staff@123`
- Staff (pending approval): `guide.meera@trekventure.com` / `Staff@123`
- Trekker: `trekker.arjun@example.com` / `User@123`

## Project structure

```
app.py              # App factory, admin seeding, public routes
config.py            # Config (secret key, DB URI)
extensions.py        # db, login_manager singletons
models.py            # User, Trek, Booking (SQLAlchemy models)
helpers.py            # role_required decorator
auth.py               # /register, /login, /logout
admin.py              # Admin blueprint: treks, staff, users, bookings, search
staff.py              # Staff blueprint: assigned treks, updates, participants
user.py               # User blueprint: browse/search/book treks, history, profile
templates/            # Jinja2 templates (base.html + per-role folders)
static/css/style.css  # Custom styling on top of Bootstrap 5
seed_demo.py           # Optional demo-data seeder
```

## Notes

- Database is created programmatically via SQLAlchemy models (no manual DB Browser use).
- Passwords are hashed with Werkzeug's `generate_password_hash`.
- No JavaScript is used for core logic — only Bootstrap's bundled JS for UI
  components (navbar collapse, modals) and browser `confirm()` dialogs.
