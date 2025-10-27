# ProjektMaster - Setup and Run Guide

## Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Initialize the database:
```bash
flask --app app init-db
```

3. Run the application:
```bash
python app.py
```

The application will be available at: http://localhost:5000

## First Steps

1. Open your browser and go to http://localhost:5000
2. Click on "Registrácia" to create a new account
3. Fill in the registration form
4. Login with your credentials
5. You'll be redirected to your dashboard

## Project Structure

```
project/
├── app.py                 # Main Flask application
├── schema.sql            # Database schema
├── requirements.txt      # Python dependencies
├── templates/            # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── register.html
│   ├── login.html
│   ├── dashboard.html
│   └── profile.html
└── static/              # Static files
    ├── css/
    │   └── style.css
    └── js/
        └── main.js
```

## Features Implemented

✅ User Registration with validation
✅ User Login/Logout with session management
✅ Password hashing (secure)
✅ Dashboard with statistics
✅ User profile page
✅ Responsive design
✅ Flash messages for user feedback
✅ SQLite database with full schema

## Next Steps

- Implement project creation
- Add task management
- Implement document upload
- Add RAG/AI chat functionality

## Database

The SQLite database file `project_management.db` will be created automatically when you run `flask init-db`.

## Security Notes

For production:
- Change the SECRET_KEY in app.py
- Use environment variables for sensitive data
- Enable HTTPS
- Add CSRF protection


cd "/Users/dobak/Library/Mobile Documents/com~apple~CloudDocs/docs/MATUR/ODBORNE/project" && python3 app.py