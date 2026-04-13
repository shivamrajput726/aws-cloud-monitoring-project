"""
WSGI entrypoint for production servers (Gunicorn).

Gunicorn command example:
  gunicorn --bind 127.0.0.1:3000 wsgi:app
"""

from sample_app import create_app

# Gunicorn imports `app` from this module.
app = create_app()

