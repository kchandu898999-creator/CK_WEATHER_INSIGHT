# CK Weather Insight

This repository contains the CK Weather Insight Django application.

Deployment notes:

- Set environment variables as in `.env.example`.
- Install dependencies:

```bash
pip install -r requirements.txt
```

- Run collectstatic before serving in production:

```bash
python manage.py collectstatic --noinput
```

- Use Gunicorn to serve the app (Procfile provided):

```bash
gunicorn weather_project.wsgi
```

- Ensure `DEBUG=False` and `ALLOWED_HOSTS` are set in production.
- The project uses WhiteNoise for static file serving in production.

