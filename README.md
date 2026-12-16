# Red Devils Market - Part 2

A Django eCommerce application for Manchester United supporters. Buyers can browse products from different stores, keep items in a session cart, check out, receive an invoice email and leave product reviews. Vendors can manage their stores and products. Part 2 adds a role-protected REST API and a page that consumes sample posts from JSONPlaceholder.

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
python -m pip install -r requirements.txt
```

Create the local database tables and run the development server:

```bash
python manage.py migrate
python manage.py runserver
```

Open <http://127.0.0.1:8000/> in a browser. Stop the server with `Control-C`.

## API

The API uses JSON and supports Basic and session authentication. Send a username and password with Basic authentication, or sign in to the site and use the session cookie.

| Method | Endpoint | Access |
| --- | --- | --- |
| `GET` | `/api/vendors/<vendor_id>/stores/` | Signed-in buyer or vendor |
| `GET` | `/api/stores/<store_id>/products/` | Signed-in buyer or vendor; returns active, in-stock products |
| `POST` | `/api/stores/` | Signed-in vendor; creates a store owned by that account |
| `POST` | `/api/stores/<store_id>/products/add/` | The vendor who owns the store |
| `GET` | `/api/vendor/reviews/` | Signed-in vendor; returns reviews for their products |

POST requests should use a JSON body. For example, a vendor can create a store with:

```json
{
  "name": "Stretford End Shop",
  "description": "Match-day gear for United supporters."
}
```

The signed-in vendor is assigned as the store owner. Product creation uses the store ID in the endpoint, and the API checks that the signed-in vendor owns it.

## JSONPlaceholder posts

Open <http://127.0.0.1:8000/external-posts/> to load sample posts from JSONPlaceholder. Add `?userId=1` to filter by a sample user. If the external service is unavailable, the page displays a fallback message.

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

The tests cover the existing buyer and vendor flows, API authentication and ownership permissions, API responses, post filtering, and the fallback when the external API is unavailable. External API tests use a mocked response so they do not depend on network access.

The project uses SQLite for local development. By default, Django's console email backend prints password reset links and invoice emails in the terminal instead of sending real emails. For delivery through an SMTP provider, set `EMAIL_BACKEND` to `django.core.mail.backends.smtp.EmailBackend` and set `DEFAULT_FROM_EMAIL` to an approved sender address. Provide `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_TLS`, `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD` as environment variables. Do not put email credentials in the project files. Password reset links are handled by Django's built-in password reset views.

The development server generates a temporary secret key when `DJANGO_SECRET_KEY` is not set. Set `DJANGO_SECRET_KEY` explicitly and set `DJANGO_DEBUG=false` when running outside local development. `DJANGO_ALLOWED_HOSTS` accepts a comma-separated host list.
