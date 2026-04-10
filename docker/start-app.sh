#!/bin/sh
set -e

until nc -z db 5432; do
  echo "Waiting for database..."
  sleep 1
done

until nc -z redis 6379; do
  echo "Waiting for redis..."
  sleep 1
done

flask --app run.py db upgrade
python run.py
