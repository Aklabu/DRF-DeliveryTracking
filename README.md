# Carrier Delivery Track
A comprehensive Django Rest Framework based delivery tracking system designed for logistics companies to manage drivers, companies, warehouses, and load sheets efficiently.


## Core Features
#### Core Modules

- Accounts Management: Driver authentication and profile management with admin approval system

- Companies and Warehouses: Complete CRUD operations for companies and their warehouses

- Load Sheet Management: Comprehensive load sheet system with header, tasks, and footer

- Driver Interface: Mobile-friendly API for drivers to manage orders

- Tracking System: Public API for tracking shipments by job ID

#### Authentication and Security

- JWT-based authentication using SimpleJWT

- Role-based access control (Admin, Driver)

- Admin approval system for drivers

- Password management with OTP-based reset

#### Load Sheet Features

- Auto-generated 4-digit load sheet IDs (0001, 0002, 0003, etc.)

- Auto-generated 6-digit task IDs (000001, 000002, 000003, etc.)

- Task status tracking (Not Picked, Picked, Trip Start, Complete)

- Automatic total calculations for pricing

- Financial tracking with customer balances

- Automatic footer calculations for transportation costs

#### API Endpoints

- RESTful APIs with consistent response format

- Comprehensive driver mobile interface

- Public tracking endpoint for customers

- Admin management APIs

#### Admin Panel

- Custom Django admin interface with pagination (20 items per page)

- Inline editing for tasks and footers

- Export functionality

- Search and filtering capabilities

- Creation date tracking for load sheets


## Installation
#### Prerequisites

- Python 3.8 or higher

- PostgreSQL (recommended) or SQLite

- pip package manager

#### Setup Steps

  1. Clone the repository

          git clone <repository-url>
          cd delivery_tracking

  2. Create virtual environment

         python -m venv env

  3. Activate virtual environment
      #### On Windows:

          env\Scripts\activate
     
     #### On macOS/Linux:

          source env/bin/activate

  4. Install dependencies

          pip install -r requirements.txt

  5. Configure environment variables. Create a .env file in the project root:

          SECRET_KEY=your-secret-key-here
          DEBUG=True
          DATABASE_URL=sqlite:///db.sqlite3

  6. Run migrations

          python manage.py makemigrations
          python manage.py migrate

  7. Create superuser

          python manage.py createsuperuser

  8. Start development server

          python manage.py runserver


### Configuration

**Database Settings**  
The project supports both SQLite (development) and PostgreSQL (production). Update DATABASES in settings.py for production use.

**Media Files**  
Configure media storage in settings.py:

    MEDIA_URL = '/media/'
    MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

**JWT Settings**  
JWT configuration can be customized in settings.py:

    SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=1),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
    }


## User Roles
#### Admin Users

- Full system access

- Can create other admin accounts

- Approve/reject driver registrations

- Manage all data entities

#### Drivers

- Mobile interface access

- Can view and update their load sheets

- Update task statuses

- Manage their profile


## Permissions
#### API Permissions

- Public endpoints: Tracking search

- Authenticated endpoints: Driver profile management

- Driver-only endpoints: Order management

- Admin-only endpoints: System management

## Deployment
#### Production Checklist

- Set DEBUG=False

- Configure production database

- Set up static files serving

- Configure HTTPS

- Set up proper logging

- Configure email backend

- Set up monitoring


## License
This project is proprietary software. All rights reserved.

## Support
For support and questions:

- Check API documentation at /api/docs/

- Review admin panel help texts

- Examine server logs for error details





