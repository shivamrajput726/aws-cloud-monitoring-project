"""
Local/dev entrypoint for the sample Flask app.

Production note:
- In AWS EC2 + systemd, this project runs the app using Gunicorn (see `ec2/systemd/sample-app.service`).
- This file is mainly for local development: `python app/app.py`.
"""

import os

from sample_app import create_app


app = create_app()


if __name__ == "__main__":
    # The Flask dev server is not recommended for production because it is single-process
    # and not tuned for performance/security. Use Gunicorn behind Nginx instead.
    port = int(os.environ.get("PORT", "3000"))
    app.run(host="0.0.0.0", port=port)

