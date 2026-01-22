#!/bin/bash 
python manage.py collectstatic --noinput 
python manage.py migrate --noinput 
gunicorn Complaint_Management_System.wsgi:application --bind 0.0.0.0:$PORT
