#!/bin/bash
set -e

echo "Running init_env.py ..."
python auto_init_env.py

# -----------------------------
# Collect Static Files
# -----------------------------
echo "Collecting static files ..."
python manage.py collectstatic --noinput

# -----------------------------
# Migrations
# -----------------------------
echo "Applying migrations ..."
python manage.py makemigrations
python manage.py makemigrations planning
python manage.py makemigrations poultry_cutting_production
python manage.py makemigrations production
python manage.py migrate

# -----------------------------
# Create superuser
# -----------------------------
echo "Creating superuser (if not exists) ..."
python manage.py shell -c "
from django.contrib.auth import get_user_model;
User = get_user_model();
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin@1234');
else:
    print('Superuser already exists.')
"

# -----------------------------
# Start Django server with Gunicorn
# -----------------------------
echo "Starting Django server with Gunicorn ..."
gunicorn configs.wsgi:application --bind 0.0.0.0:8000 --workers 3 &
DJANGO_PID=$!

# -----------------------------
# Run Elasticsearch Index Builder in Background
# -----------------------------
echo "Waiting 30 seconds before running ES index builder..."
sleep 30

echo "Running Elasticsearch index builder ..."
python manage.py build_indexes &

# -----------------------------
# Wait for Django to exit
# -----------------------------
wait $DJANGO_PID