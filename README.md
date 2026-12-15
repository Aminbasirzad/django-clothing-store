# ShopFlow

A RESTful backend for an online clothing store, built with Django and Django REST Framework.

ShopFlow provides APIs for user authentication, product management, shopping carts, and order processing. It also includes API documentation with Swagger and automated tests.

## Features

- Custom user model with email-based authentication
- JWT authentication
- Product and category management
- Product variants (size, color, and stock)
- Shopping cart management
- Order creation and management
- Stock validation and restoration
- Role-based permissions
- API filtering, searching, and ordering
- Swagger API documentation
- Automated tests

## Tech Stack

- **Python**
- **Django**
- **Django REST Framework**
- **PostgreSQL**
- **Simple JWT**
- **django-filter**
- **drf-spectacular** (Swagger / OpenAPI)
- **Pillow**
- **python-dotenv**

## Project Structure

```text
ShopFlow/
|-- accounts/
|-- products/
|-- cart/
|-- orders/
|-- config/
|-- manage.py
|-- requirements.txt
|-- README.md
```

## Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/Aminbasirzad/django-clothing-store.git
cd django-clothing-store
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

**Windows:**

```cmd
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root directory.

Add the following variables:

```env
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

DB_NAME=clothing_store
DB_USER=postgres
DB_PASSWORD=your-database-password
DB_HOST=localhost
DB_PORT=5432
```

Replace the placeholder values with your local configuration.

**Important:** Never commit your `.env` file or expose your secret key and database password.

### 6. Apply database migrations

```bash
python manage.py migrate
```

### 7. Create a superuser

```bash
python manage.py createsuperuser
```

### 8. Run the development server

```bash
python manage.py runserver
```

## API Documentation

ShopFlow provides interactive API documentation using Swagger UI and OpenAPI.

After starting the development server, access:

- **Swagger UI:** http://127.0.0.1:8000/api/docs/
- **ReDoc:** http://127.0.0.1:8000/api/redoc/
- **OpenAPI Schema:** http://127.0.0.1:8000/api/schema/

## Running Tests

Run all project tests:

```bash
python manage.py test
```

Run tests for a specific application:

```bash
python manage.py test accounts
python manage.py test products
python manage.py test cart
python manage.py test orders
```

## Security Notes

- Sensitive settings are loaded from environment variables.
- The `.env` file is excluded from Git.
- JWT authentication is used for protected API endpoints.
- Administrative endpoints require appropriate permissions.