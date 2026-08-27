"""
Nexus University College Student Portal
A beginner-friendly Flask application for demonstrating authentication,
role-based access control, and security event logging for Wazuh monitoring.
"""

import os
import json
import logging
import logging.handlers
from datetime import datetime
from functools import wraps
from pathlib import Path

from flask import Flask, render_template, request, session, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SESSION_COOKIE_SECURE'] = False  # False for local testing, True for production HTTPS
app.config['SESSION_COOKIE_HTTPONLY'] = True

# File paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / 'data'
LOGS_DIR = BASE_DIR / 'logs'
USERS_FILE = DATA_DIR / 'users.json'
STUDENTS_FILE = DATA_DIR / 'students.json'

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# ============================================================================
# LOGGING SETUP
# ============================================================================

def setup_logging():
    """Configure structured security logging to logs/application.log"""
    logger = logging.getLogger('nexus_portal')
    logger.setLevel(logging.INFO)
    
    # File handler
    log_file = LOGS_DIR / 'application.log'
    handler = logging.FileHandler(log_file)
    handler.setLevel(logging.INFO)
    
    # Formatter: timestamp and key=value format
    formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    handler.setFormatter(formatter)
    
    logger.addHandler(handler)
    return logger

logger = setup_logging()

def log_security_event(event_type, **kwargs):
    """Log security events in structured key=value format"""
    # Add timestamp and event type
    log_data = {
        'event_type': event_type,
        'timestamp': datetime.utcnow().isoformat(),
        **kwargs
    }
    
    # Build log message
    log_msg = ' '.join([f'{k}={v}' for k, v in log_data.items()])
    logger.info(log_msg)

# ============================================================================
# USER MANAGEMENT
# ============================================================================

def initialize_demo_users():
    """Initialize demo users with securely hashed passwords on first run"""
    if USERS_FILE.exists():
        return  # Users already initialized
    
    # Demo user credentials - will be hashed
    demo_users = [
        {
            'username': 'student1',
            'password': 'password123',
            'role': 'student',
            'student_id': 'CS2026001',
            'full_name': 'Arjun Kumar'
        },
        {
            'username': 'student2',
            'password': 'password123',
            'role': 'student',
            'student_id': 'CS2026002',
            'full_name': 'Priya Singh'
        },
        {
            'username': 'student3',
            'password': 'password123',
            'role': 'student',
            'student_id': 'CS2026003',
            'full_name': 'Raj Patel'
        },
        {
            'username': 'admin',
            'password': 'admin123',
            'role': 'admin',
            'student_id': None,
            'full_name': 'Dr. Admin User'
        }
    ]
    
    # Hash passwords and save
    users_to_save = []
    for user in demo_users:
        user_data = {
            'username': user['username'],
            'password_hash': generate_password_hash(user['password']),
            'role': user['role'],
            'student_id': user['student_id'],
            'full_name': user['full_name']
        }
        users_to_save.append(user_data)
    
    with open(USERS_FILE, 'w') as f:
        json.dump(users_to_save, f, indent=4)

def load_users():
    """Load all users from users.json"""
    if not USERS_FILE.exists():
        return []
    with open(USERS_FILE, 'r') as f:
        return json.load(f)

def find_user(username):
    """Find a user by username"""
    users = load_users()
    for user in users:
        if user['username'] == username:
            return user
    return None

def verify_password(username, password):
    """Verify username and password"""
    user = find_user(username)
    if user and check_password_hash(user['password_hash'], password):
        return True
    return False

def load_students():
    """Load all student records from students.json"""
    if not STUDENTS_FILE.exists():
        return []
    with open(STUDENTS_FILE, 'r') as f:
        return json.load(f)

def get_student_by_id(student_id):
    """Get a specific student record by ID"""
    students = load_students()
    for student in students:
        if student['student_id'] == student_id:
            return student
    return None

# ============================================================================
# DECORATORS FOR AUTHENTICATION AND AUTHORIZATION
# ============================================================================

def login_required(f):
    """Decorator to require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            log_security_event(
                'UNAUTHORIZED_ACCESS',
                username='unknown',
                source_ip=request.remote_addr,
                path=request.path,
                reason='not_authenticated'
            )
            flash('Please log in first.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """Decorator to require admin role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            log_security_event(
                'UNAUTHORIZED_ACCESS',
                username='unknown',
                source_ip=request.remote_addr,
                path=request.path,
                reason='not_authenticated'
            )
            flash('Please log in first.', 'warning')
            return redirect(url_for('login'))
        
        if session.get('role') != 'admin':
            log_security_event(
                'UNAUTHORIZED_ACCESS',
                username=session.get('username'),
                source_ip=request.remote_addr,
                path=request.path,
                reason='insufficient_privileges'
            )
            return render_template('403.html'), 403
        
        return f(*args, **kwargs)
    return decorated_function

# ============================================================================
# ROUTES
# ============================================================================

@app.route('/')
def index():
    """Root route - redirect to login or dashboard"""
    if 'username' in session:
        if session.get('role') == 'admin':
            return redirect(url_for('admin_dashboard'))
        else:
            return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page and authentication logic"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if not username or not password:
            flash('Username and password are required.', 'danger')
            return redirect(url_for('login'))
        
        # Verify credentials
        if verify_password(username, password):
            user = find_user(username)
            
            # Create session
            session['username'] = user['username']
            session['role'] = user['role']
            session['student_id'] = user.get('student_id')
            session['full_name'] = user.get('full_name', user['username'])
            
            # Log successful login
            log_security_event(
                'SUCCESSFUL_LOGIN',
                username=username,
                source_ip=request.remote_addr
            )
            
            flash(f'Welcome, {session["full_name"]}!', 'success')
            
            # Redirect to appropriate dashboard
            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('dashboard'))
        else:
            # Log failed login
            log_security_event(
                'FAILED_LOGIN',
                username_attempted=username,
                source_ip=request.remote_addr
            )
            flash('Invalid username or password.', 'danger')
            return redirect(url_for('login'))
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Logout and clear session"""
    username = session.get('username', 'unknown')
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    """Student dashboard"""
    username = session.get('username')
    student_id = session.get('student_id')
    
    # Log user activity
    log_security_event(
        'USER_ACTIVITY',
        username=username,
        source_ip=request.remote_addr,
        action='view_dashboard'
    )
    
    student = get_student_by_id(student_id)
    
    return render_template(
        'dashboard.html',
        username=username,
        student=student,
        full_name=session.get('full_name')
    )

@app.route('/profile')
@login_required
def profile():
    """Student profile page"""
    username = session.get('username')
    student_id = session.get('student_id')
    
    log_security_event(
        'USER_ACTIVITY',
        username=username,
        source_ip=request.remote_addr,
        action='view_profile'
    )
    
    student = get_student_by_id(student_id)
    
    return render_template('profile.html', student=student)

@app.route('/attendance')
@login_required
def attendance():
    """Student attendance page"""
    username = session.get('username')
    student_id = session.get('student_id')
    
    log_security_event(
        'USER_ACTIVITY',
        username=username,
        source_ip=request.remote_addr,
        action='view_attendance'
    )
    
    student = get_student_by_id(student_id)
    
    return render_template('attendance.html', student=student)

@app.route('/marks')
@login_required
def marks():
    """Student marks page"""
    username = session.get('username')
    student_id = session.get('student_id')
    
    log_security_event(
        'USER_ACTIVITY',
        username=username,
        source_ip=request.remote_addr,
        action='view_marks'
    )
    
    student = get_student_by_id(student_id)
    
    return render_template('marks.html', student=student)

@app.route('/courses')
@login_required
def courses():
    """Student courses page"""
    username = session.get('username')
    student_id = session.get('student_id')
    
    log_security_event(
        'USER_ACTIVITY',
        username=username,
        source_ip=request.remote_addr,
        action='view_courses'
    )
    
    student = get_student_by_id(student_id)
    
    return render_template('courses.html', student=student)

@app.route('/admin')
@admin_required
def admin_dashboard():
    """Admin dashboard"""
    username = session.get('username')
    
    log_security_event(
        'USER_ACTIVITY',
        username=username,
        source_ip=request.remote_addr,
        action='view_admin_dashboard'
    )
    
    students = load_students()
    num_students = len(students)
    
    return render_template(
        'admin.html',
        num_students=num_students,
        full_name=session.get('full_name')
    )

@app.route('/admin/students')
@admin_required
def admin_students():
    """Admin student records page"""
    username = session.get('username')
    
    log_security_event(
        'USER_ACTIVITY',
        username=username,
        source_ip=request.remote_addr,
        action='view_student_records'
    )
    
    students = load_students()
    
    return render_template('students.html', students=students)

@app.route('/admin/students/<student_id>')
@admin_required
def admin_student_detail(student_id):
    """Admin view student details"""
    username = session.get('username')
    
    log_security_event(
        'USER_ACTIVITY',
        username=username,
        source_ip=request.remote_addr,
        action=f'view_student_details_{student_id}'
    )
    
    student = get_student_by_id(student_id)
    
    if not student:
        return render_template('404.html'), 404
    
    return render_template('student_detail.html', student=student)

@app.route('/health')
def health():
    """Health check endpoint"""
    return {
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'service': 'Nexus University College Student Portal'
    }, 200

# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(403)
def forbidden(error):
    """Handle 403 Forbidden"""
    username = session.get('username', 'unknown')
    log_security_event(
        'UNAUTHORIZED_ACCESS',
        username=username,
        source_ip=request.remote_addr,
        path=request.path,
        reason='access_forbidden'
    )
    return render_template('403.html'), 403

@app.errorhandler(404)
def not_found(error):
    """Handle 404 Not Found (not logged as security event)"""
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 Internal Server Error"""
    username = session.get('username', 'unknown')
    log_security_event(
        'SYSTEM_ERROR',
        username=username,
        source_ip=request.remote_addr,
        path=request.path,
        error='internal_server_error'
    )
    return render_template('500.html'), 500

# ============================================================================
# INITIALIZATION AND RUNNING
# ============================================================================

def run_app():
    """Initialize and run the Flask application"""
    # Initialize demo users on first run
    initialize_demo_users()
    
    # Get configuration from environment
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    port = int(os.getenv('FLASK_PORT', 5000))
    debug = os.getenv('FLASK_ENV', 'development') == 'development'
    
    print(f"\n{'='*60}")
    print(f"Nexus University College Student Portal")
    print(f"{'='*60}")
    print(f"Starting on {host}:{port}")
    print(f"Demo Users:")
    print(f"  Student: student1 / password123")
    print(f"  Student: student2 / password123")
    print(f"  Student: student3 / password123")
    print(f"  Admin:   admin / admin123")
    print(f"Logs: {LOGS_DIR}/application.log")
    print(f"{'='*60}\n")
    
    app.run(host=host, port=port, debug=debug)

if __name__ == '__main__':
    run_app()
