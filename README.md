# Track Demo Backend

A comprehensive Django Rest Framework based delivery tracking system designed for logistics companies to manage drivers, companies, warehouses, and load sheets efficiently.

## Core Features

### Core Modules
* Accounts Management: Driver authentication and profile management with admin approval system
* Companies and Warehouses: Complete CRUD operations for companies and their warehouses
* Load Sheet Management: Comprehensive load sheet system with header, tasks, and footer
* Driver Interface: Mobile-friendly API for drivers to manage orders
* Tracking System: Public API for tracking shipments by job ID

### Authentication and Security
* JWT-based authentication using SimpleJWT
* Role-based access control (Admin, Driver)
* Admin approval system for drivers
* Password management with OTP-based reset

### Load Sheet Features
* Auto-generated 4-digit load sheet IDs (0001, 0002, 0003, etc.)
* Auto-generated 6-digit task IDs (000001, 000002, 000003, etc.)
* Task status tracking (Not Picked, In Transit, Complete)
* Automatic total calculations for pricing
* Financial tracking with customer balances
* Automatic footer calculations for transportation costs

### API Endpoints
* RESTful APIs with consistent response format
* Comprehensive driver mobile interface
* Public tracking endpoint for customers
* Admin management APIs

### Admin Panel
* Custom Django admin interface with pagination
* Inline editing for tasks and footers
* Export functionality
* Search and filtering capabilities
* Creation date tracking for load sheets

## Installation

### Prerequisites
* Python 3.8 or higher
* PostgreSQL (recommended) or SQLite
* pip package manager

### Setup Steps

1. **Clone the repository**

```bash
git clone <repository-url>
cd delivery_tracking
```

2. **Create virtual environment**

```bash
python -m venv env
```

3. **Activate virtual environment**

On Windows:
```bash
env\Scripts\activate
```

On macOS/Linux:
```bash
source env/bin/activate
```

4. **Install dependencies**

```bash
pip install -r requirements.txt
```

5. **Configure environment variables**

Create a `.env` file in the project root with the following configuration:

```dotenv
# Django Settings (REQUIRED)
SECRET_KEY=your-secret-key-here
DEBUG=True
# ALLOWED_HOSTS=movingwyze.com,www.movingwyze.com  # Uncomment for production

# Database Configuration
# For development (SQLite - default)
# DATABASE_URL=sqlite:///db.sqlite3

# For production (PostgreSQL - recommended)
# DATABASE_URL=postgres://delivery_user:secure_password@localhost:5432/delivery_tracking

# Email Configuration (REQUIRED for password reset and notifications)
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-specific-password
DEFAULT_FROM_EMAIL=your-email@gmail.com

# Time Zone Configuration
TIME_ZONE=America/New_York
```

**Important Notes:**
* For Gmail, use an [App Password](https://support.google.com/accounts/answer/185833) instead of your regular password
* Generate a strong SECRET_KEY using: `python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'`
* Never commit the `.env` file to version control

6. **Run migrations**

```bash
python manage.py makemigrations
python manage.py migrate
```

7. **Create superuser**

```bash
python manage.py createsuperuser
```

8. **Start development server**

```bash
python manage.py runserver
```

## Configuration

### Database Settings
The project supports both SQLite (development) and PostgreSQL (production). 

**Development (SQLite):**
```dotenv
# Leave DATABASE_URL commented or use:
DATABASE_URL=sqlite:///db.sqlite3
```

**Production (PostgreSQL):**
```dotenv
DATABASE_URL=postgres://username:password@hostname:5432/database_name
```

## User Roles

### Admin Users
* Full system access
* Can create other admin accounts
* Approve/reject driver registrations
* Manage all data entities

### Drivers
* Mobile interface access
* Can view and update their load sheets
* Update task statuses
* Manage their profile

## Permissions

### API Permissions
* Public endpoints: Tracking search
* Authenticated endpoints: Driver profile management
* Driver-only endpoints: Order management
* Admin-only endpoints: System management

### Environment-Specific Settings

**Development:**
```dotenv
DEBUG=True
DATABASE_URL=sqlite:///db.sqlite3
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

**Production:**
```dotenv
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DATABASE_URL=postgres://user:pass@host:5432/dbname
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
# ... other email settings
```

## License
This project is proprietary software. All rights reserved.

## Support
For support and questions:
* Check API documentation at `/api/docs/`
* Review admin panel help texts
* Examine server logs for error details