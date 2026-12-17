# NearHand

A local services booking app built with Django: customers search and book, providers manage listings and requests.
This is a personal portfolio project.

## Features
- Customer and provider accounts
- Search by keyword, city and category, with pagination
- Booking with live free-time lookup (JSON endpoint) and double-booking prevention
- Provider dashboard: accept, decline, complete; customers can cancel
- Mobile-friendly pages, Django admin, tests

## Run locally
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    export DJANGO_DEBUG=1            # PowerShell: $env:DJANGO_DEBUG="1"
    python manage.py makemigrations marketplace
    python manage.py migrate
    python manage.py seed_demo
    python manage.py test
    python manage.py runserver

Commit the generated file in `marketplace/migrations/` before deploying.
Demo logins: `demo_customer` / `demo_provider`, password `demo-pass-123`.

## Deploy
Set `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_ORIGINS` (e.g. `https://yourapp.example`),
`DATABASE_URL` and `DJANGO_SECURE=1`.

    Build: pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate
    Start: gunicorn config.wsgi

## Possible next steps
Online payments, reviews, email or WhatsApp notifications, provider working hours.
