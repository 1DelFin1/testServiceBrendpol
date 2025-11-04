#!/bin/sh

echo "Waiting DB"
while ! nc -z db 5432; do
  sleep 0.1
done
echo "DB started"

python manage.py makemigrations

python manage.py migrate

python manage.py createadmin --username admin --password password --noinput

for file in /app/testingApp/fixtures/*.json; do
    if [ -f "$file" ]; then
        echo "Loading $file"
        python manage.py loaddata "$file"
    fi
done

python manage.py collectstatic --noinput

exec gunicorn testServiceBrendpol.wsgi:application --bind 0.0.0.0:8000
