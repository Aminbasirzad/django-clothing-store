# ShopFlow

A RESTful backend for an online clothing store, built with Django and Django REST Framework.

ShopFlow provides APIs for user authentication, product management, shopping carts, and order processing. It uses PostgreSQL for data storage, JWT for authentication, Docker for containerization, and Swagger for interactive API documentation.

## Features

- Custom user model with email-based authentication
- JWT authentication
- Product and category management
- Product variants (size, color, and stock)
- Shopping cart management
- Order creation, retrieval, and cancellation
- Product stock validation and restoration
- Role-based permissions
- API filtering, searching, and ordering
- Pagination
- Swagger / OpenAPI documentation
- Automated tests

## Tech Stack

- Python
- Django
- Django REST Framework
- PostgreSQL
- Simple JWT
- django-filter
- drf-spectacular
- Pillow
- python-dotenv
- Docker & Docker Compose
- GitHub Actions

## Project Structure

```text
ShopFlow/
├── accounts/
├── products/
├── cart/
├── orders/
├── config/
├── .github/
│   └── workflows/
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── requirements.txt
├── manage.py
└── README.md
```

## Getting Started with Docker

### Prerequisites

- Git
- Docker Desktop

### 1. Clone the repository

```bash
git clone https://github.com/Aminbasirzad/django-clothing-store.git
cd django-clothing-store
```

### 2. Configure environment variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

DB_NAME=clothing_store
DB_USER=postgres
DB_PASSWORD=your-database-password
DB_HOST=db
DB_PORT=5432
```

Replace the placeholder values with your own credentials.

**Never commit your `.env` file or expose sensitive credentials.**

### 3. Build and start the containers

```bash
docker compose up --build -d
```

### 4. Apply database migrations

```bash
docker compose exec web python manage.py migrate
```

### 5. Create a superuser

```bash
docker compose exec web python manage.py createsuperuser
```

### 6. Run the tests

```bash
docker compose exec web python manage.py test
```

### 7. Stop the containers

```bash
docker compose down
```

## API Documentation

After starting the application, access the documentation:

- **Swagger UI:** http://localhost:8000/api/docs/
- **ReDoc:** http://localhost:8000/api/redoc/
- **OpenAPI Schema:** http://localhost:8000/api/schema/

## Running Tests

Run all tests inside Docker:

```bash
docker compose exec web python manage.py test
```

Run tests for a specific application:

```bash
docker compose exec web python manage.py test accounts
docker compose exec web python manage.py test products
docker compose exec web python manage.py test cart
docker compose exec web python manage.py test orders
```

## Security Notes

- Sensitive settings are loaded from environment variables.
- The `.env` file should be excluded from Git.
- JWT authentication protects restricted API endpoints.
- Administrative operations require appropriate permissions.
- Production deployments should use `DEBUG=False`, secure environment variables, and a production-ready WSGI or ASGI server.

## Development Status

- Dockerized development environment
- PostgreSQL database integration
- Automated test suite
- API documentation with Swagger / OpenAPI
- GitHub Actions test workflow