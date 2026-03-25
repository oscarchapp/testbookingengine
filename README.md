
# PMS

A small open-source hotel Property Management System (PMS) built with Django.

## Features

- Create, cancel and view bookings per room
- Check room availability by date range and guest count
- Search bookings by code or customer name
- Edit booking contact details and dates
- Dashboard with today's stats: new bookings, arriving/departing guests, total invoiced, occupancy %
- Filter rooms by name
- Room detail view with full booking history

## Local setup

### Option A — Docker (recommended)

```bash
# 1. Copy environment file
cp .env.example .env

# 2. Build and start
docker compose up --build
```

Access the app at http://localhost:8000

### Option B — Virtualenv

```bash
# 1. Create and activate a virtual environment
python3 -m venv env
source env/bin/activate        # On Windows: env\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Copy environment file
cp .env.example .env

# 4. Run the development server
python manage.py runserver
```

Access the app at http://localhost:8000

### Running tests

**Option A — Docker:**

```bash
docker compose run --rm \
  -e STATICFILES_STORAGE=django.contrib.staticfiles.storage.StaticFilesStorage \
  testservice python manage.py test pms --verbosity=2
```

**Option B — Virtualenv:**

```bash
STATICFILES_STORAGE=django.contrib.staticfiles.storage.StaticFilesStorage \
  python manage.py test pms --verbosity=2
```

## Django admin

Available at http://localhost:8000/admin — default credentials: `admin` / `admin`.

> **Change the admin password before deploying to any shared environment.**

## Environment variables

| Variable | Default | Description |
|---|---|---|
| `SECRET_KEY` | insecure dev key | Django secret key. Generate a new one for production. |
| `DEBUG` | `True` | Set to `False` in production. |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1,0.0.0.0` | Comma-separated list of allowed hosts. |
| `STATICFILES_STORAGE` | WhiteNoise manifest storage | Override with `django.contrib.staticfiles.storage.StaticFilesStorage` for tests. |
| `DJANGO_SETTINGS_MODULE` | `chapp.settings` | Django settings module. |

## TODO List / Improvements

- Handle and create error pages
- Validate dates for checkin/checkout in serverside
- Check for room availability exactly before save data in DB
- Change date or define date range in dashboard
- Improve and add more data in dashboard


## License
[![MIT License](https://img.shields.io/apm/l/atomic-design-ui.svg?)](https://choosealicense.com/licenses/mit/)


