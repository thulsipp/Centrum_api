
# 🌐 CENTRUM – Backend API (Django REST Framework)

Centrum is a backend system built with Django and Django REST Framework. It provides complete management of employees, companies, attendance, site visits, and customers. The system uses Celery + Redis for asynchronous tasks, PostgreSQL/SQLite for data storage, and includes Swagger API documentation.

✨ Features
1️⃣ Users Module

Signup, Signin

JWT Authentication

Logout / Logout-all

Password reset via OTP

Change password

2️⃣ Company Module

Create, retrieve, update, delete company info

Company locations for reference in attendance/site visits

3️⃣ Attendance Module

Employee check-in & check-out

Photo upload & server timestamp

Location tracking (latitude & longitude)

Attendance history

Company location validation

4️⃣ Site Visit Module

Check-in at shop location

Shop list API

Site visit history

Photo upload and timestamp

5️⃣ Customer Module (New)

Import CSV files asynchronously using Celery

CRUD operations: Create, Retrieve, Update, Delete

List customers with pagination and sorting

Redis cache for GET list requests for performance

API endpoint for CSV import

🔥 Technologies Used

Django 5

Django REST Framework

Celery (Async tasks)

Redis (Caching)

SQLite / PostgreSQL (Database)

Swagger (drf-yasg)
🗂 Key Functionalities
Authentication

JWT based

OTP password reset

Change password

Attendance

Check-in & Check-out

GPS & photo tracking

Attendance history

Site Visit

Shop check-in

Photo & timestamp

Site visit history
Customer

CSV import

CRUD APIs

Pagination & sorting

Redis caching

💡 Notes

Ensure Redis server is running before using asynchronous tasks.

Celery worker must be started for background CSV import.

Cache TTL can be configured in settings.py.
🏁 Conclusion

The Centrum backend is a full-fledged management system with modern features like:

Async task handling (Celery + Redis)

Efficient caching

CSV import for customers

Complete CRUD operations

Pagination & sorting support

