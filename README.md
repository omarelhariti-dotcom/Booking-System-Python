# Booking Management System

A professional Python command-line application for managing users and booking dates using CSV files and pandas. The project is designed to be easy to understand, easy to extend, and ready to run locally without a database.

## Features
- Add new users with a unique ID.
- Display all users and search by name or email.
- Update and delete user information safely.
- Book a date with validation and duplicate prevention.
- View available and occupied dates in a simple booking calendar.
- Automatically load and save data from CSV on startup and after each change.
- Validate input such as email format, age, gender, and empty values.

## Project architecture
The application is split into clean modules so each responsibility is isolated:
- main.py: interactive menu and program entry point.
- database.py: CSV storage and date helpers.
- users.py: user management logic and validation.
- bookings.py: booking rules and availability reporting.

## Installation
1. Clone or open the project folder.
2. Create a virtual environment (recommended):

```bash
python3 -m venv .venv
source .venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage
Run the application from the project directory:

```bash
python3 main.py
```

Example workflow:
1. Add a user.
2. Book a date for that user.
3. View booking availability.
4. Update or delete the user as needed.

## Project structure

```text
Booking-System/
├── main.py
├── database.py
├── users.py
├── bookings.py
├── user_data.csv
├── requirements.txt
├── README.md
└── .gitignore
```

## Notes
The application uses CSV files for persistence to keep the project simple, portable, and suitable for learning or portfolio purposes.

