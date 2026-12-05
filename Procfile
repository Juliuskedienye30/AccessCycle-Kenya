web: cd backend && flask --app run db upgrade && flask --app run seed && gunicorn -b 0.0.0.0:$PORT -w 2 run:app
