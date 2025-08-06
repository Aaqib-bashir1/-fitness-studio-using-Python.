# Fitness Studio Booking System

A Django REST API-based fitness studio management system that allows users to book workout classes, manage bookings, and handle user authentication with timezone support.

## Features

### Authentication & Security
- **JWT Authentication** for secure API access
- User registration, login, and logout functionality
- Custom user model with email-based authentication
- Token-based session management

### Class Management
- Admin panel for creating and managing workout classes
- Support for multiple workout types (Yoga, Cardio, HIIT, Strength Training, Zumba)
- Timezone-aware class scheduling (IST, UTC, EST, PST, GMT, JST, AEST)
- Real-time availability tracking

### Booking System
- Book workout classes with spot count selection
- View bookings by email (authenticated or public search)
- Cancel confirmed bookings
- Automatic booking completion after class ends
- Email notifications for booking confirmations, cancellations, and completions

### Timezone Support
- Create classes in any supported timezone
- View class times in your preferred timezone
- Automatic UTC storage with display conversion

### Email Notifications
- Booking confirmation emails
- Cancellation notification emails
- Class completion emails
- Console-based email backend for development

## Technology Stack

- **Backend**: Django 5.2.4
- **API**: Django REST Framework 3.15.2
- **Authentication**: JWT (djangorestframework-simplejwt)
- **Database**: SQLite (development)
- **Timezone**: pytz for timezone handling
- **Email**: Django email framework

## Prerequisites

- Python 3.8+
- pip (Python package manager)
- Virtual environment (recommended)

## Installation & Setup

### 1. Clone the Repository
```bash
git clone <repository-url>
cd fitness_studio
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
Create a `.env` file in the project root:
```env
# Security
DEBUG=True
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DATABASE_ENGINE=django.db.backends.sqlite3
DATABASE_NAME=db.sqlite3

# Email Configuration
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
DEFAULT_FROM_EMAIL=noreply@fitnessstudio.com

# Timezone
TIME_ZONE=Asia/Kolkata
USE_TZ=True
```

### 5. Database Setup
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 6. Run Development Server
```bash
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/`

## Testing with Postman

### Base URL
Set up your Postman environment with:
- **Base URL**: `http://127.0.0.1:8000`

### Authentication Flow

#### 1. Register User
**Request:**
```
POST {{base_url}}/users/register/
```

**Headers:**
```
Content-Type: application/json
```

**Body (JSON):**
```json
{
    "email": "john@example.com",
    "password": "securepassword123",
    "first_name": "John",
    "last_name": "Doe"
}
```

**Response:**
```json
{
    "message": "User registered successfully",
    "user": {
        "id": 1,
        "email": "john@example.com",
        "first_name": "John",
        "last_name": "Doe"
    }
}
```

#### 2. Login to Get JWT Tokens
**Request:**
```
POST {{base_url}}/users/login/
```

**Headers:**
```
Content-Type: application/json
```

**Body (JSON):**
```json
{
    "email": "john@example.com",
    "password": "securepassword123"
}
```

**Response:**
```json
{
    "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "user": {
        "id": 1,
        "email": "john@example.com",
        "first_name": "John"
    }
}
```

**Important:** Copy the `access` token for authenticated requests!

### Class Management APIs

#### 3. List Available Classes
**Request:**
```
GET {{base_url}}/api/classes/?timezone=IST
```

**Headers:**
```
Content-Type: application/json
```

**Response:**
```json
{
    "message": "Workout sessions retrieved successfully",
    "count": 2,
    "timezone": "IST",
    "current_time": "2025-08-05 15:30:00 IST",
    "classes": [
        {
            "id": 1,
            "name": "Yoga",
            "duration": 60,
            "max_capacity": 20,
            "instructor": "Jane Smith",
            "available_slots": 18,
            "time_ist": "2025-08-06 15:30:00 IST",
            "time_utc": "2025-08-06 10:00:00 UTC",
            "time_user_timezone": "2025-08-06 15:30:00 IST"
        }
    ]
}
```

### Booking Management APIs

#### 4. Book a Class
**Request:**
```
POST {{base_url}}/api/book/
```

**Headers:**
```
Content-Type: application/json
```

**Body (JSON):**
```json
{
    "class_id": 1,
    "client_name": "John Doe",
    "client_email": "john@example.com",
    "count": 2
}
```

**Response:**
```json
{
    "message": "Booking confirmed successfully",
    "booking": {
        "id": 1,
        "workout": 1,
        "client_name": "John Doe",
        "client_email": "john@example.com",
        "count": 2,
        "status": "confirmed",
        "booking_date": "2025-08-05T10:30:00Z"
    }
}
```

#### 5. View My Bookings (Authenticated)
**Request:**
```
GET {{base_url}}/api/bookings/
```

**Headers:**
```
Content-Type: application/json
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
```

**Response:**
```json
{
    "message": "Your bookings retrieved successfully",
    "email": "john@example.com",
    "count": 1,
    "bookings": [
        {
            "id": 1,
            "workout_details": {
                "name": "Yoga",
                "instructor": "Jane Smith",
                "time": "2025-08-06T10:00:00Z"
            },
            "count": 2,
            "status": "confirmed"
        }
    ]
}
```

#### 6. View Bookings by Email (Public)
**Request:**
```
POST {{base_url}}/api/bookings/
```

**Headers:**
```
Content-Type: application/json
```

**Body (JSON):**
```json
{
    "email": "client@example.com"
}
```

#### 7. View Cancellable Bookings
**Request:**
```
GET {{base_url}}/api/bookings/cancel/
```

**Headers:**
```
Content-Type: application/json
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
```

**Response:**
```json
{
    "message": "Your confirmed bookings (available for cancellation)",
    "email": "john@example.com",
    "count": 1,
    "bookings": [
        {
            "id": 1,
            "workout_details": {
                "name": "Yoga",
                "time": "2025-08-06T10:00:00Z"
            },
            "status": "confirmed"
        }
    ]
}
```

#### 8. Cancel Specific Booking
**Request:**
```
DELETE {{base_url}}/api/bookings/1/cancel/
```

**Headers:**
```
Content-Type: application/json
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
```

**Response:**
```json
{
    "message": "Booking cancelled successfully",
    "cancelled_booking": {
        "id": 1,
        "workout_name": "Yoga",
        "workout_time": "2025-08-06T10:00:00Z",
        "status": "cancelled"
    },
    "workout_info": {
        "available_slots_now": 20,
        "max_capacity": 20
    }
}
```

#### 9. Logout
**Request:**
```
POST {{base_url}}/users/logout/
```

**Headers:**
```
Content-Type: application/json
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
```

### Timezone Information

#### 10. Get Timezone Info
**Request:**
```
GET {{base_url}}/api/timezone-info/
```

**Headers:**
```
Content-Type: application/json
```

**Response:**
```json
{
    "message": "Timezone information retrieved successfully",
    "default_timezone": "IST",
    "timezones": {
        "IST": {
            "name": "Asia/Kolkata (IST)",
            "current_time": "2025-08-05 15:30:00 IST",
            "utc_offset": "+0530"
        },
        "UTC": {
            "name": "UTC",
            "current_time": "2025-08-05 10:00:00 UTC",
            "utc_offset": "+0000"
        }
    }
}
```

## Postman Collection Setup

### Environment Variables
Create a Postman environment with these variables:
- `base_url`: `http://127.0.0.1:8000`
- `access_token`: (set this after login)

### Authorization Setup
For authenticated endpoints, use:
- **Type**: Bearer Token
- **Token**: `{{access_token}}`

### Testing Workflow
1. **Register** a new user
2. **Login** and copy the access token
3. **Set the token** in your environment variable
4. **List classes** to see available workouts
5. **Book a class** using class ID
6. **View your bookings** (authenticated)
7. **Cancel a booking** if needed
8. **Logout** when done

## Admin Panel

Access the Django admin panel at `http://127.0.0.1:8000/admin/` to:

- Create and manage workout classes
- View all bookings and their statuses
- Manage user accounts
- Monitor system activity

### Creating Workout Classes

1. Login to admin panel
2. Go to "Workouts" → "Add Workout"
3. Fill in details:
   - **Name**: Choose from predefined workout types
   - **Duration**: Class duration in minutes
   - **Max Capacity**: Maximum participants
   - **Instructor**: Instructor name
   - **Time**: Class date and time
   - **Created Timezone**: Timezone for the class

## Automatic Features

### Booking Status Management
- **Confirmed**: Initial booking status
- **Cancelled**: When user cancels booking
- **Completed**: Automatically set 10 minutes after class ends

### Email Notifications
- **Confirmation**: Sent when booking is confirmed
- **Cancellation**: Sent when booking is cancelled
- **Completion**: Sent when class is completed

### Capacity Management
- Real-time availability tracking
- Automatic capacity updates on booking/cancellation
- Prevents overbooking



