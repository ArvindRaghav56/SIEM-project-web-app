# Nexus University College Student Portal

A beginner-friendly Flask web application for demonstrating authentication, role-based access control, and security event logging. Designed as a realistic college student portal for monitoring with Wazuh SIEM.

## Project Overview

This is a simple, understandable Flask application that:
- Provides student and admin authentication
- Implements role-based access control (RBAC)
- Displays realistic college portal features (dashboard, profile, marks, attendance, courses)
- Generates structured security events for monitoring
- Stores all data locally (JSON files) for demonstration purposes

**Important**: This is NOT a complete college ERP system. It is intentionally simple and focused on security event generation for Wazuh monitoring.

## Features

### Student Features
- Secure login with username/password
- Dashboard with student information
- Profile page
- Attendance records
- Academic marks
- Enrolled courses
- Logout

### Admin Features
- Admin login and dashboard
- View all student records
- View detailed student information
- Monitor portal statistics

### Security Features
- Password hashing using Werkzeug
- Flask session-based authentication
- Role-based access control (student vs admin)
- Structured security logging to `logs/application.log`
- Protection against unauthorized access
- Automatic demo user initialization

## Technology Stack

- **Backend**: Python 3.10+ with Flask
- **Frontend**: HTML5, CSS3, Jinja2 templates
- **Authentication**: Flask sessions, Werkzeug password hashing
- **Data Storage**: JSON files (local)
- **Logging**: Python logging module
- **Environment**: `.env` file configuration

## Installation & Setup

### Prerequisites
- Python 3.10 or 3.11
- pip (Python package manager)
- Git (optional)

### Windows Setup (Step by Step)

#### 1. Extract/Clone the Project
If you have the project as a zip file, extract it to your desired location:
```
C:\Users\YourUsername\Desktop\Clg project website
```

#### 2. Open Command Prompt
Navigate to the project directory:
```cmd
cd C:\Users\YourUsername\Desktop\Clg project website
```

#### 3. Create a Virtual Environment
```cmd
python -m venv venv
```

If `python` doesn't work, try:
```cmd
python3 -m venv venv
```

#### 4. Activate the Virtual Environment
```cmd
venv\Scripts\activate
```

You should see `(venv)` at the beginning of your command prompt line.

#### 5. Install Dependencies
```cmd
pip install -r requirements.txt
```

#### 6. Create `.env` File
Copy the example environment file:
```cmd
copy .env.example .env
```

Edit `.env` if needed (optional for local testing):
```
FLASK_ENV=development
FLASK_SECRET_KEY=your-super-secret-key-change-this-in-production
FLASK_HOST=0.0.0.0
FLASK_PORT=5000
```

#### 7. Run the Application
```cmd
python app.py
```

You should see output like:
```
============================================================
Nexus University College Student Portal
============================================================
Starting on 0.0.0.0:5000
Demo Users:
  Student: student1 / password123
  Student: student2 / password123
  Student: student3 / password123
  Admin:   admin / admin123
Logs: C:\Users\...\logs\application.log
============================================================
```

#### 8. Access the Portal
Open your web browser and go to:
```
http://localhost:5000
```

You will be redirected to the login page.

### Deactivating the Virtual Environment
When you're done working on the project:
```cmd
deactivate
```

## Demo Credentials

### Student Accounts
```
Username: student1
Password: password123

Username: student2
Password: password123

Username: student3
Password: password123
```

### Admin Account
```
Username: admin
Password: admin123
```

All demo users are created automatically on the first run. Passwords are securely hashed.

## Project Directory Structure

```
nexus-university-student-portal/
├── app.py                    # Main Flask application
├── requirements.txt          # Python dependencies
├── .env.example             # Example environment variables
├── .gitignore               # Git ignore file
├── README.md                # This file
│
├── templates/               # HTML templates
│   ├── base.html           # Base template (navigation, layout)
│   ├── login.html          # Login page
│   ├── dashboard.html      # Student dashboard
│   ├── profile.html        # Student profile
│   ├── attendance.html     # Attendance records
│   ├── marks.html          # Academic marks
│   ├── courses.html        # Enrolled courses
│   ├── admin.html          # Admin dashboard
│   ├── students.html       # Admin: student list
│   ├── student_detail.html # Admin: student details
│   ├── 403.html            # Access denied error
│   ├── 404.html            # Page not found error
│   └── 500.html            # Server error page
│
├── static/                  # Static files
│   └── style.css           # Custom CSS stylesheet
│
├── data/                    # Data files (created on first run)
│   ├── users.json          # User accounts with hashed passwords
│   ├── students.json       # Student records and academic data
│   └── student_records.txt # File for Wazuh FIM monitoring
│
└── logs/                    # Log files (created on first run)
    └── application.log      # Security events and activities
```

## Authentication & Roles

### How Authentication Works

1. **Login**: User submits username and password on `/login`
2. **Verification**: Password is verified against the hashed password in `data/users.json`
3. **Session Creation**: On successful login, user information is stored in Flask session
4. **Authorization**: Protected routes check if user is logged in and has correct role

### Role-Based Access Control

**Student Role**
- Can access: `/dashboard`, `/profile`, `/attendance`, `/marks`, `/courses`
- Cannot access: `/admin`, `/admin/students`

**Admin Role**
- Can access: `/admin`, `/admin/students`, `/admin/students/<student_id>`
- Cannot access: Student pages (redirected)

### Security Events Logged

**SUCCESSFUL_LOGIN**
- Event: User successfully logs in
- Log: `event_type=SUCCESSFUL_LOGIN username=student1 source_ip=192.168.x.x`

**FAILED_LOGIN**
- Event: Wrong password or invalid username
- Log: `event_type=FAILED_LOGIN username_attempted=admin source_ip=192.168.x.x`

**UNAUTHORIZED_ACCESS**
- Event: User tries to access protected resource without permission
- Log: `event_type=UNAUTHORIZED_ACCESS username=student1 source_ip=192.168.x.x path=/admin reason=insufficient_privileges`

**USER_ACTIVITY**
- Event: User performs an action (view dashboard, view marks, etc.)
- Log: `event_type=USER_ACTIVITY username=student1 source_ip=192.168.x.x action=view_marks`

**SYSTEM_ERROR**
- Event: Server-side error occurs
- Log: `event_type=SYSTEM_ERROR username=student1 source_ip=192.168.x.x path=/marks error=internal_server_error`

## Logging System

### Log Location
```
logs/application.log
```

### Log Format
Structured key=value format with automatic timestamps:
```
2026-08-27 14:35:22,123 - INFO - event_type=SUCCESSFUL_LOGIN username=student1 source_ip=127.0.0.1
2026-08-27 14:35:45,456 - INFO - event_type=USER_ACTIVITY username=student1 source_ip=127.0.0.1 action=view_dashboard
```

### Log Monitoring with Wazuh

The application logs are designed to be monitored by Wazuh SIEM:

1. **Configure Wazuh Agent** to monitor `logs/application.log`
2. **Create Wazuh Rules** to detect:
   - Multiple failed login attempts
   - Unauthorized access attempts
   - Admin page access
   - Suspicious user activities

3. **File Integrity Monitoring**: Monitor `data/student_records.txt` for changes

Example Wazuh Agent configuration:
```xml
<localfile>
    <location>C:\Path\To\nexus-university-student-portal\logs\application.log</location>
    <log_format>syslog</log_format>
</localfile>

<localfile>
    <location>C:\Path\To\nexus-university-student-portal\data\student_records.txt</location>
    <log_format>syslog</log_format>
</localfile>
```

## API Routes

### Authentication
- `GET /` - Redirect to login or dashboard
- `GET /login` - Display login page
- `POST /login` - Process login (form submission)
- `GET /logout` - Clear session and logout

### Student Routes
- `GET /dashboard` - Student dashboard (requires login)
- `GET /profile` - Student profile (requires login)
- `GET /attendance` - Attendance records (requires login)
- `GET /marks` - Academic marks (requires login)
- `GET /courses` - Enrolled courses (requires login)

### Admin Routes
- `GET /admin` - Admin dashboard (requires admin role)
- `GET /admin/students` - List all students (requires admin role)
- `GET /admin/students/<student_id>` - View student details (requires admin role)

### Utility
- `GET /health` - Health check endpoint (returns JSON status)

## Running on Ubuntu/Linux

### Prerequisites
```bash
sudo apt update
sudo apt install python3.11 python3.11-venv python3.11-dev python3-pip
```

### Setup
```bash
cd ~/nexus-university-student-portal
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python3 app.py
```

### Access from Another Machine
Find the Ubuntu machine's IP address:
```bash
hostname -I
```

From another machine on the network, access:
```
http://UBUNTU_IP_ADDRESS:5000
```

### Running as a Service (Ubuntu)
Create a systemd service file at `/etc/systemd/system/nexus-portal.service`:
```ini
[Unit]
Description=Nexus University College Student Portal
After=network.target

[Service]
User=www-data
WorkingDirectory=/home/username/nexus-university-student-portal
Environment="PATH=/home/username/nexus-university-student-portal/venv/bin"
ExecStart=/home/username/nexus-university-student-portal/venv/bin/python app.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Then enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable nexus-portal
sudo systemctl start nexus-portal
sudo systemctl status nexus-portal
```

## Troubleshooting

### "Command not found: python"
Try `python3` instead of `python`:
```cmd
python3 -m venv venv
python3 app.py
```

### "ModuleNotFoundError: No module named 'flask'"
Make sure the virtual environment is activated:
```cmd
venv\Scripts\activate
pip install -r requirements.txt
```

### "Address already in use"
Another application is using port 5000. Either:
1. Close the other application
2. Change the port in `.env`:
```
FLASK_PORT=5001
```

### "Permission denied" on Linux/Ubuntu
Check file permissions:
```bash
chmod u+x app.py
```

### Logs not being created
Ensure the `logs/` directory exists:
```bash
mkdir logs
```

The application should create it automatically on first run.

### Cannot access from another machine
1. Check firewall settings
2. Ensure `FLASK_HOST=0.0.0.0` in `.env`
3. Find your machine's IP: `ipconfig` (Windows) or `hostname -I` (Linux)
4. Access via `http://YOUR_IP:5000`

## Data Security Notes

⚠️ **Important Security Considerations**:

1. **Demo Only**: This application is for demonstration purposes only
2. **No Production Use**: Do not use in production without significant security hardening
3. **Hashed Passwords**: All passwords are hashed, not stored in plaintext
4. **HTTPS Required**: Use HTTPS in production (not HTTP)
5. **Secret Key**: Change the `FLASK_SECRET_KEY` in production
6. **No Sensitive Data**: All data in this application is dummy/demo data
7. **Logging**: Security events are logged but not encrypted; protect log files in production

## Testing Scenarios

### Test 1: Successful Login
1. Go to `http://localhost:5000/login`
2. Enter: `student1` / `password123`
3. Check logs for `SUCCESSFUL_LOGIN` event

### Test 2: Failed Login
1. Go to login page
2. Enter: `student1` / `wrongpassword`
3. Check logs for `FAILED_LOGIN` event

### Test 3: Unauthorized Admin Access
1. Log in as `student1`
2. Try to access `http://localhost:5000/admin`
3. Should see "403 Access Denied"
4. Check logs for `UNAUTHORIZED_ACCESS` event

### Test 4: Protected Page Without Login
1. Clear browser cookies or use private/incognito mode
2. Try to access `http://localhost:5000/marks`
3. Should redirect to login
4. Check logs for `UNAUTHORIZED_ACCESS` event

### Test 5: Student Data Isolation
1. Log in as `student1`
2. View profile - shows student1's data only
3. Log out, log in as `student2`
4. View profile - shows student2's data only

### Test 6: Admin View All Records
1. Log in as `admin`
2. Go to Student Records
3. Should see all three students
4. Click "View" to see detailed information

### Test 7: File Monitoring
1. Manually edit `data/student_records.txt`
2. Add a new student record
3. Wazuh FIM will detect the change

## File Integrity Monitoring (FIM)

The following file is set up for Wazuh File Integrity Monitoring:
```
data/student_records.txt
```

To test FIM:
1. Edit the file manually
2. Add or modify student information
3. Wazuh agent should detect the change
4. Alert should appear in Wazuh dashboard

## Configuration

### Environment Variables (`.env` file)

```
# Flask Environment
FLASK_ENV=development              # Set to 'production' for deployment
FLASK_SECRET_KEY=your-secret-key   # Change this in production!

# Network
FLASK_HOST=0.0.0.0                 # Bind to all interfaces
FLASK_PORT=5000                    # Port number
```

## Project Structure Explanation

### Why These Technologies?

- **Flask**: Lightweight, beginner-friendly Python web framework
- **Jinja2**: Simple templating language (learned in HTML/CSS courses)
- **JSON**: Simple data format, no database needed
- **Werkzeug**: Flask includes secure password hashing
- **Python Logging**: Built-in, standard, no external dependencies

### Why No Database?

This project intentionally avoids databases because:
1. Simpler for beginners
2. Data persists in JSON files
3. Focus on security concepts, not database administration
4. Easier to modify demo data for testing

## Future Enhancements

Possible improvements (not included in v1.0):
- Database integration (SQLite, PostgreSQL)
- Email notifications
- Two-factor authentication
- API endpoints
- Student-admin messaging
- Grade submissions interface
- Course enrollment management
- More sophisticated access control

## Support & Documentation

### Included Files
- `README.md` - This documentation
- `requirements.txt` - Python dependencies
- `.env.example` - Example configuration
- `app.py` - Main application code with detailed comments
- HTML templates - Clean, readable code
- `style.css` - Well-commented stylesheet

### Key Documentation Files
- **Wazuh Integration**: See "Logging System" section above
- **Security Events**: See "Authentication & Roles" section above
- **Troubleshooting**: See "Troubleshooting" section above

## License

This project is created for educational purposes in a private security monitoring lab.

## Version

**Nexus University College Student Portal v1.0**
- Release Date: August 27, 2026
- Python 3.10+
- Flask 2.3+

---

**For questions or issues**, refer to the troubleshooting section or check the application logs at `logs/application.log`.
