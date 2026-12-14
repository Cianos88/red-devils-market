# Red Devils Market

A Django eCommerce application for Manchester United supporters. Buyers can browse products from different stores, keep items in a session cart, check out, receive an invoice email and leave product reviews. Vendors can manage their stores and products.

## Requirements

- Python 3.10 or later
- Git and pip

## Setup

Clone the repository and enter the project folder.

```bash
git clone https://github.com/Cianos88/red-devils-market.git
cd red-devils-market
```

If you already downloaded the coursework folder, open the directory containing `manage.py` instead.

Create and activate a virtual environment on macOS or Linux.

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install Django:

```bash
pip install -r requirements.txt
```

Create the local database tables and run the development server:

```bash
python manage.py migrate
python manage.py runserver
```

Open <http://127.0.0.1:8000/> in a browser. Stop the server with `Control-C`.

To create an administrator account for the Django admin site, run:

```bash
python manage.py createsuperuser
```

Then visit <http://127.0.0.1:8000/admin/>.

## Tests

Run the application tests with:

```bash
python manage.py test shop
```

The project uses SQLite for local development. By default, Django's console email backend prints password reset links and invoice emails in the terminal instead of sending real emails. For delivery through an SMTP provider, set `EMAIL_BACKEND` to `django.core.mail.backends.smtp.EmailBackend` and set `DEFAULT_FROM_EMAIL` to an approved sender address. Provide `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_TLS`, `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD` as environment variables. Do not put email credentials in the project files. Password reset links are handled by Django's built-in password reset views.

The development server generates a temporary secret key when `DJANGO_SECRET_KEY` is not set. Set `DJANGO_SECRET_KEY` explicitly and set `DJANGO_DEBUG=false` when running outside local development. `DJANGO_ALLOWED_HOSTS` accepts a comma-separated host list.
