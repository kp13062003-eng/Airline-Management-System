# Airline Management System

Airline Management System is a Flask-based web application integrated with a MySQL database. It allows users to search for available flights, book tickets, select seats, manage their bookings, and download flight tickets.

The application also provides an Admin Dashboard where administrators can manage airports, airplanes, flights, and customer bookings.

## Features

### User Features

- User Registration and Login
- User Login
- Search Flights by Source, Destination, and Travel Date
- View Available Flights
- Seat Selection
- Online Flight Booking
- View My Bookings
- Cancel Flight Bookings
- Generate and Download PDF Flight Tickets
- Secure Password Hashing

### Admin Features

- Admin Login
- Admin Dashboard
- Add Airports
- Add Airplanes
- Add Flights
- View All Customer Bookings
- Monitor Flight and Booking Details
- Manage Airline Operations

## Technologies Used

- Python
- Flask
- MySQL
- MySQL Connector
- HTML
- CSS
- JavaScript
- VS Code
- Git and GitHub

## Project Structure

```text
Airline Management System/
│
├── app.py
├── database.py
├── airline db script.sql
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── templates/
│   ├── add_airplane.html
│   ├── add_airport.html
│   ├── add_flight.html
│   ├── admin_bookings.html
│   ├── admin_dashboard.html
│   ├── base.html
│   ├── flight_results.html
│   ├── login.html
│   ├── my_bookings.html
│   ├── register.html
│   ├── search_flight.html
│   └── select_seat.html
│
└── static/
    ├── css/
    │   └── style.css
    │
    └── js/
        └── main.js
```

## Installation

### 1. Clone Repository

```bash
git clone https://github.com/kp13062003-eng/Airline-Management-System.git
cd Airline-Management-System
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

### 3. Activate Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file using `.env.example` as a reference.

Configure:

- Flask Secret Key
- MySQL Password

Make sure to use your own secret key and MySQL password.

### 6. Setup MySQL Database

- Open MySQL Workbench.
- Create or import the database using `airline db script.sql`.
- Make sure the database name matches the configuration in `database.py`.
- Configure your MySQL credentials in the `.env` file.

### 7. Run Application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

## Future Improvements

- Online Payment Gateway Integration
- Email Booking Confirmation
- Flight Booking History and Reports
- Improved Admin Dashboard
- Deployment on Cloud Platforms

## Author

**Kavita Rajendra Patil**