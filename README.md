# Dormitory Management System

A modern, SaaS-style web application for managing university dormitories. Built with Django, Tailwind CSS, and Flowbite.

## 🚀 Key Features
- **Modern SaaS Dashboard**: Real-time stats and data visualization using Chart.js.
- **Room Management**: Full CRUD for dormitory rooms with capacity and status tracking.
- **Student Directory**: Comprehensive student record management with profile photos.
- **Registration Workflow**: Automated room allocation request and approval system.
- **Payment Tracking**: Manage rent payments with verification status.
- **System Notifications**: Dynamic alerts for important system events.
- **Dark Mode Support**: Fully integrated dark/light theme switching.

## 🛠️ Technology Stack
- **Backend**: Django (Python)
- **Frontend**: Tailwind CSS, Alpine.js, Flowbite, DaisyUI
- **Database**: SQLite3
- **Icons**: FontAwesome, Heroicons
- **Charts**: Chart.js
- **Environment**: python-dotenv

## 📦 Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd quan-ly-ky-tuc-xa
   ```

2. **Install dependencies**:
   ```bash
   python -m pip install -r requirements.txt
   # Or install core packages manually:
   python -m pip install django django-environ python-dotenv pillow
   ```

3. **Configure Environment**:
   - Rename `.env.example` to `.env` (or use the provided `.env`).
   - Ensure `SECRET_KEY` and `DEBUG` are set.

4. **Run Migrations**:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Seed the database**:
   ```bash
   python manage.py seed_dormitory
   ```

6. **Start the server**:
   ```bash
   python manage.py runserver
   ```

## 👥 Default Accounts
- **Admin**: `admin` / `admin123`
- **Student**: `student1` / `student123`

## 📄 Documentation
- [Software Requirements Specification (SRS)](SRS.md)
- [Entity-Relationship Diagram (ERD)](ERD.md)
