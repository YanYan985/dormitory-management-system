# Software Requirements Specification (SRS) - Dormitory Management System

## 1. Introduction
### 1.1 Purpose
The purpose of this document is to provide a comprehensive description of the Dormitory Management System. It will explain the system's purpose, scope, features, and target audience.

### 1.2 Scope
The Dormitory Management System is an integrated web-based platform designed to automate and streamline dormitory administration. It manages student information, room allocation, registrations, and payment tracking.

## 2. Overall Description
### 2.1 User Classes and Characteristics
- **Guest**: Non-authenticated visitors. Can view general system info and register for an account.
- **User (Student)**: Authenticated students. Can view their own profile, room registration status, and payment history.
- **Admin**: System administrators with full control. Can manage rooms, students, registrations, payments, and view reports.

### 2.2 Functional Requirements
1. **User Authentication**: Secure Login/Register/Logout.
2. **Dashboard**: Real-time stats and data visualization.
3. **Room Management**: CRUD operations for dormitory rooms.
4. **Student Directory**: CRUD operations for student records.
5. **Registration Workflow**: Students can request rooms; Admins approve/reject.
6. **Payment System**: Track monthly rent and maintain payment history.
7. **System Notifications**: Real-time alerts for system events.
8. **Reports & Analytics**: Visual charts for occupancy and revenue.

## 3. Technology Stack
- **Framework**: Django (Python)
- **Frontend**: Tailwind CSS, Flowbite, DaisyUI, Alpine.js
- **Database**: SQLite3 (Development)
- **Icons & Fonts**: Heroicons, Lucide, Inter, Poppins
- **Charts**: Chart.js

## 4. UI/UX Principles
- Modern SaaS aesthetic (clean UI, soft shadows, rounded corners).
- Mobile-responsive design.
- Accessible navigation with sidebar and navbar.
