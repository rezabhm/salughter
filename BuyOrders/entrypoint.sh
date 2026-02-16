#!/bin/bash
set -e

echo "🔧 Running init_env.py ..."
python auto_init_env.py

# -----------------------------
# Collect Static Files
# -----------------------------
echo "🧹 Collecting static files ..."
python manage.py collectstatic --noinput

# -----------------------------
# Migrations
# -----------------------------
echo "📦 Applying migrations ..."
python manage.py makemigrations
python manage.py makemigrations buy
python manage.py makemigrations core
python manage.py makemigrations orders
python manage.py migrate

# -----------------------------
# Create superuser
# -----------------------------
echo "⚙️ Creating superuser (if not exists) ..."
python manage.py shell -c "
from django.contrib.auth import get_user_model;
User = get_user_model();
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin@1234');
else:
    print('Superuser already exists.')
"

# -----------------------------
# Determine if DEBUG is True
# -----------------------------
DEBUG=$(python -c "from django.conf import settings; print(settings.DEBUG)")

# -----------------------------
# Start Django server
# -----------------------------
if [ "$DJANGO_DEBUG" = "True" ]; then
    echo "🛠️ DEBUG=True → Starting Django runserver (development mode)..."
    python manage.py runserver 0.0.0.0:8000 &
else
    echo "🚀 DEBUG=False → Starting Gunicorn (production mode)..."
    gunicorn configs.wsgi:application --bind 0.0.0.0:8000 --workers 3 &
fi

DJANGO_PID=$!

# -----------------------------
# Run Elasticsearch Index Builder in Background
# -----------------------------
echo "⏳ Waiting 30 seconds before running ES index builder..."
sleep 30

echo "🛠️ Running Elasticsearch index builder ..."
python manage.py build_indexes &

# -----------------------------
# Wait for Django to exit
# -----------------------------
wait $DJANGO_PID
