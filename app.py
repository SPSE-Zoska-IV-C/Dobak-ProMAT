"""
Main Flask application entry point
Internal Project Management System with AI Document Chat
"""
import os
import json
from flask import Flask, render_template, redirect, url_for, flash, request, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import sqlite3
from datetime import datetime
import calendar

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['DATABASE'] = 'project_management.db'

# Use pbkdf2:sha256 method for Python 3.9 compatibility
HASH_METHOD = 'pbkdf2:sha256'

# Database helper functions
def get_db():
    """Get database connection"""
    db = sqlite3.connect(app.config['DATABASE'])
    db.row_factory = sqlite3.Row
    return db

def init_db():
    """Initialize database with schema"""
    db = get_db()
    with app.open_resource('schema.sql', mode='r') as f:
        db.cursor().executescript(f.read())
    db.commit()

# Authentication decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Musíte sa prihlásiť.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Routes
@app.route('/')
def index():
    """Landing page"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        full_name = request.form.get('full_name', '').strip()
        password = request.form.get('password', '')
        password_confirm = request.form.get('password_confirm', '')
        
        # Validation
        errors = []
        if not username or len(username) < 3:
            errors.append('Používateľské meno musí mať aspoň 3 znaky.')
        if not email or '@' not in email:
            errors.append('Zadajte platnú emailovú adresu.')
        if not full_name:
            errors.append('Zadajte celé meno.')
        if not password or len(password) < 6:
            errors.append('Heslo musí mať aspoň 6 znakov.')
        if password != password_confirm:
            errors.append('Heslá sa nezhodujú.')
        
        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('register.html')
        
        # Check if user exists
        db = get_db()
        existing_user = db.execute(
            'SELECT id FROM users WHERE username = ? OR email = ?',
            (username, email)
        ).fetchone()
        
        if existing_user:
            flash('Používateľské meno alebo email už existuje.', 'danger')
            return render_template('register.html')
        
        # Create user
        password_hash = generate_password_hash(password, method=HASH_METHOD)
        try:
            db.execute(
                '''INSERT INTO users (username, email, full_name, password_hash, role, created_at)
                   VALUES (?, ?, ?, ?, ?, ?)''',
                (username, email, full_name, password_hash, 'member', datetime.now())
            )
            db.commit()
            flash('Registrácia úspešná! Môžete sa prihlásiť.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            db.rollback()
            flash('Nastala chyba pri registrácii. Skúste znova.', 'danger')
            print(f"Registration error: {e}")
        finally:
            db.close()
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if not username or not password:
            flash('Vyplňte všetky polia.', 'danger')
            return render_template('login.html')
        
        db = get_db()
        user = db.execute(
            'SELECT * FROM users WHERE username = ? OR email = ?',
            (username, username)
        ).fetchone()
        db.close()
        
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['full_name'] = user['full_name']
            session['role'] = user['role']
            flash(f'Vitajte, {user["full_name"]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Neplatné prihlasovacie údaje.', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('Boli ste odhlásený.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard"""
    db = get_db()
    
    # Get user's projects
    projects = db.execute('''
        SELECT p.*, 
               COUNT(DISTINCT t.id) as task_count,
               COUNT(DISTINCT d.id) as document_count
        FROM projects p
        LEFT JOIN project_members pm ON p.id = pm.project_id
        LEFT JOIN tasks t ON p.id = t.project_id
        LEFT JOIN documents d ON p.id = d.project_id
        WHERE p.owner_id = ? OR pm.user_id = ?
        GROUP BY p.id
        ORDER BY p.created_at DESC
    ''', (session['user_id'], session['user_id'])).fetchall()
    
    # Get recent tasks assigned to user
    recent_tasks = db.execute('''
        SELECT t.*, p.name as project_name
        FROM tasks t
        JOIN projects p ON t.project_id = p.id
        WHERE t.assignee_id = ?
        ORDER BY t.created_at DESC
        LIMIT 5
    ''', (session['user_id'],)).fetchall()
    
    # Get statistics
    stats = {
        'total_projects': len(projects),
        'total_tasks': db.execute('SELECT COUNT(*) as count FROM tasks WHERE assignee_id = ?', 
                                 (session['user_id'],)).fetchone()['count'],
        'pending_tasks': db.execute('''SELECT COUNT(*) as count FROM tasks 
                                      WHERE assignee_id = ? AND status IN ("todo", "in_progress")''', 
                                   (session['user_id'],)).fetchone()['count'],
        'total_documents': sum(p['document_count'] for p in projects)
    }
    
    db.close()
    
    return render_template('dashboard.html', 
                         projects=projects, 
                         recent_tasks=recent_tasks,
                         stats=stats)

@app.route('/profile')
@login_required
def profile():
    """User profile page"""
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    db.close()
    return render_template('profile.html', user=user)

@app.route('/projects', methods=['GET'])
@login_required
def projects_list():
    """List all projects with filtering and search"""
    db = get_db()
    
    # Get filter parameters
    status_filter = request.args.get('status', '')
    search_query = request.args.get('search', '').strip()
    sort_by = request.args.get('sort', 'created_desc')  # created_desc, created_asc, name_asc, name_desc
    
    # Build query
    query = '''
        SELECT p.*, u.username as owner_name,
               COUNT(DISTINCT t.id) as task_count,
               COUNT(DISTINCT d.id) as document_count,
               COUNT(DISTINCT CASE WHEN t.status != 'completed' THEN t.id END) as active_tasks
        FROM projects p
        LEFT JOIN users u ON p.owner_id = u.id
        LEFT JOIN tasks t ON p.id = t.project_id
        LEFT JOIN documents d ON p.id = d.project_id
        WHERE p.owner_id = ? OR p.id IN (
            SELECT project_id FROM project_members WHERE user_id = ?
        )
    '''
    
    params = [session['user_id'], session['user_id']]
    
    # Apply filters
    if status_filter:
        query += ' AND p.status = ?'
        params.append(status_filter)
    
    if search_query:
        query += ' AND (p.name LIKE ? OR p.description LIKE ?)'
        search_pattern = f'%{search_query}%'
        params.extend([search_pattern, search_pattern])
    
    query += ' GROUP BY p.id'
    
    # Apply sorting
    if sort_by == 'created_desc':
        query += ' ORDER BY p.created_at DESC'
    elif sort_by == 'created_asc':
        query += ' ORDER BY p.created_at ASC'
    elif sort_by == 'name_asc':
        query += ' ORDER BY p.name ASC'
    elif sort_by == 'name_desc':
        query += ' ORDER BY p.name DESC'
    
    projects = db.execute(query, params).fetchall()
    
    # Get statistics
    stats = db.execute('''
        SELECT 
            COUNT(*) as total,
            SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END) as active,
            SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed,
            SUM(CASE WHEN status = 'archived' THEN 1 ELSE 0 END) as archived
        FROM projects
        WHERE owner_id = ? OR id IN (
            SELECT project_id FROM project_members WHERE user_id = ?
        )
    ''', [session['user_id'], session['user_id']]).fetchone()
    
    db.close()
    
    return render_template('projects_list.html', 
                         projects=projects, 
                         stats=stats,
                         current_status=status_filter,
                         search_query=search_query,
                         sort_by=sort_by)

@app.route('/tasks', methods=['GET'])
@login_required
def tasks_list():
    """List all tasks with filtering and search"""
    db = get_db()
    
    # Get filter parameters
    status_filter = request.args.get('status', '')
    priority_filter = request.args.get('priority', '')
    project_filter = request.args.get('project', '')
    search_query = request.args.get('search', '').strip()
    sort_by = request.args.get('sort', 'created_desc')
    
    # Build query - using assignee_id from tasks table (single assignee)
    query = '''
        SELECT t.*, p.name as project_name, u.username as creator_name,
               au.username as assignee_name
        FROM tasks t
        LEFT JOIN projects p ON t.project_id = p.id
        LEFT JOIN users u ON t.created_by = u.id
        LEFT JOIN users au ON t.assignee_id = au.id
        WHERE (p.owner_id = ? OR p.id IN (
            SELECT project_id FROM project_members WHERE user_id = ?
        ) OR t.assignee_id = ?)
    '''
    
    params = [session['user_id'], session['user_id'], session['user_id']]
    
    # Apply filters
    if status_filter:
        query += ' AND t.status = ?'
        params.append(status_filter)
    
    if priority_filter:
        query += ' AND t.priority = ?'
        params.append(priority_filter)
    
    if project_filter:
        query += ' AND t.project_id = ?'
        params.append(int(project_filter))
    
    if search_query:
        query += ' AND (t.title LIKE ? OR t.description LIKE ?)'
        search_pattern = f'%{search_query}%'
        params.extend([search_pattern, search_pattern])
    
    # Apply sorting
    if sort_by == 'created_desc':
        query += ' ORDER BY t.created_at DESC'
    elif sort_by == 'created_asc':
        query += ' ORDER BY t.created_at ASC'
    elif sort_by == 'priority':
        query += ' ORDER BY CASE t.priority WHEN "high" THEN 1 WHEN "medium" THEN 2 WHEN "low" THEN 3 END'
    elif sort_by == 'due_date':
        query += ' ORDER BY t.due_date ASC NULLS LAST'
    
    tasks = db.execute(query, params).fetchall()
    
    # Get user's projects for filter dropdown
    projects = db.execute('''
        SELECT DISTINCT p.id, p.name
        FROM projects p
        WHERE p.owner_id = ? OR p.id IN (
            SELECT project_id FROM project_members WHERE user_id = ?
        )
        ORDER BY p.name
    ''', [session['user_id'], session['user_id']]).fetchall()
    
    # Get statistics
    stats = db.execute('''
        SELECT 
            COUNT(DISTINCT t.id) as total,
            SUM(CASE WHEN t.status = 'todo' THEN 1 ELSE 0 END) as todo,
            SUM(CASE WHEN t.status = 'in_progress' THEN 1 ELSE 0 END) as in_progress,
            SUM(CASE WHEN t.status = 'done' THEN 1 ELSE 0 END) as completed,
            SUM(CASE WHEN t.priority = 'high' THEN 1 ELSE 0 END) as high_priority
        FROM tasks t
        LEFT JOIN projects p ON t.project_id = p.id
        WHERE (p.owner_id = ? OR p.id IN (
            SELECT project_id FROM project_members WHERE user_id = ?
        ) OR t.assignee_id = ?)
    ''', [session['user_id'], session['user_id'], session['user_id']]).fetchone()
    
    db.close()
    
    return render_template('tasks_list.html',
                         tasks=tasks,
                         projects=projects,
                         stats=stats,
                         current_status=status_filter,
                         current_priority=priority_filter,
                         current_project=project_filter,
                         search_query=search_query,
                         sort_by=sort_by)

@app.route('/documents', methods=['GET'])
@login_required
def documents_list():
    """List all documents with filtering and search"""
    db = get_db()
    
    # Get filter parameters
    project_filter = request.args.get('project', '')
    search_query = request.args.get('search', '').strip()
    sort_by = request.args.get('sort', 'created_desc')
    
    # Build query
    query = '''
        SELECT d.*, p.name as project_name, u.username as uploader_name
        FROM documents d
        LEFT JOIN projects p ON d.project_id = p.id
        LEFT JOIN users u ON d.uploaded_by = u.id
        WHERE p.owner_id = ? OR p.id IN (
            SELECT project_id FROM project_members WHERE user_id = ?
        )
    '''
    
    params = [session['user_id'], session['user_id']]
    
    # Apply filters
    if project_filter:
        query += ' AND d.project_id = ?'
        params.append(int(project_filter))
    
    if search_query:
        query += ' AND (d.filename LIKE ? OR d.extracted_text LIKE ?)'
        search_pattern = f'%{search_query}%'
        params.extend([search_pattern, search_pattern])
    
    # Apply sorting
    if sort_by == 'created_desc':
        query += ' ORDER BY d.uploaded_at DESC'
    elif sort_by == 'created_asc':
        query += ' ORDER BY d.uploaded_at ASC'
    elif sort_by == 'name_asc':
        query += ' ORDER BY d.filename ASC'
    elif sort_by == 'name_desc':
        query += ' ORDER BY d.filename DESC'
    
    documents = db.execute(query, params).fetchall()
    
    # Get user's projects for filter dropdown
    projects = db.execute('''
        SELECT DISTINCT p.id, p.name
        FROM projects p
        WHERE p.owner_id = ? OR p.id IN (
            SELECT project_id FROM project_members WHERE user_id = ?
        )
        ORDER BY p.name
    ''', [session['user_id'], session['user_id']]).fetchall()
    
    # Get statistics
    stats = db.execute('''
        SELECT 
            COUNT(*) as total,
            SUM(file_size) as total_size
        FROM documents d
        LEFT JOIN projects p ON d.project_id = p.id
        WHERE p.owner_id = ? OR p.id IN (
            SELECT project_id FROM project_members WHERE user_id = ?
        )
    ''', [session['user_id'], session['user_id']]).fetchone()
    
    db.close()
    
    return render_template('documents_list.html',
                         documents=documents,
                         projects=projects,
                         stats=stats,
                         current_project=project_filter,
                         search_query=search_query,
                         sort_by=sort_by)

@app.route('/projects/create', methods=['GET', 'POST'])
@login_required
def create_project():
    """Create a new project"""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        
        # Validation
        if not name or len(name) < 3:
            flash('Názov projektu musí mať aspoň 3 znaky.', 'danger')
            return render_template('project_create.html')
        
        # Create project
        db = get_db()
        try:
            cursor = db.execute(
                '''INSERT INTO projects (name, description, owner_id, status, created_at)
                   VALUES (?, ?, ?, 'active', ?)''',
                (name, description, session['user_id'], datetime.now())
            )
            project_id = cursor.lastrowid
            db.commit()
            
            # Log the action
            db.execute(
                '''INSERT INTO audit_logs (user_id, action, entity_type, entity_id, details, created_at)
                   VALUES (?, 'create', 'project', ?, ?, ?)''',
                (session['user_id'], project_id, f'Created project: {name}', datetime.now())
            )
            db.commit()
            
            flash(f'Projekt "{name}" bol úspešne vytvorený!', 'success')
            return redirect(url_for('project_detail', project_id=project_id))
        except Exception as e:
            db.rollback()
            flash('Nastala chyba pri vytváraní projektu.', 'danger')
            print(f"Project creation error: {e}")
        finally:
            db.close()
    
    return render_template('project_create.html')

@app.route('/projects/<int:project_id>')
@login_required
def project_detail(project_id):
    """View project details"""
    db = get_db()
    
    # Get project with owner info
    project = db.execute('''
        SELECT p.*, u.full_name as owner_name, u.username as owner_username
        FROM projects p
        JOIN users u ON p.owner_id = u.id
        WHERE p.id = ?
    ''', (project_id,)).fetchone()
    
    if not project:
        db.close()
        flash('Projekt nebol nájdený.', 'danger')
        return redirect(url_for('dashboard'))
    
    # Check if user has access
    is_owner = project['owner_id'] == session['user_id']
    member = db.execute(
        'SELECT * FROM project_members WHERE project_id = ? AND user_id = ?',
        (project_id, session['user_id'])
    ).fetchone()
    
    if not is_owner and not member:
        db.close()
        flash('Nemáte oprávnenie k tomuto projektu.', 'danger')
        return redirect(url_for('dashboard'))
    
    # Get project tasks
    tasks = db.execute('''
        SELECT t.*, u.full_name as assignee_name
        FROM tasks t
        LEFT JOIN users u ON t.assignee_id = u.id
        WHERE t.project_id = ?
        ORDER BY 
            CASE t.status
                WHEN 'todo' THEN 1
                WHEN 'in_progress' THEN 2
                WHEN 'review' THEN 3
                WHEN 'done' THEN 4
            END,
            t.created_at DESC
    ''', (project_id,)).fetchall()
    
    # Get all assignees for each task
    tasks_with_assignees = []
    for task in tasks:
        task_dict = dict(task)
        assignees = db.execute('''
            SELECT u.id, u.full_name
            FROM task_assignees ta
            JOIN users u ON ta.user_id = u.id
            WHERE ta.task_id = ?
            ORDER BY ta.assigned_at
        ''', (task['id'],)).fetchall()
        task_dict['assignees'] = assignees
        task_dict['assignee_ids'] = [a['id'] for a in assignees]
        tasks_with_assignees.append(task_dict)
    
    # Get project documents
    documents = db.execute('''
        SELECT d.*, u.full_name as uploaded_by_name
        FROM documents d
        JOIN users u ON d.uploaded_by = u.id
        WHERE d.project_id = ?
        ORDER BY d.uploaded_at DESC
    ''', (project_id,)).fetchall()
    
    # Get project members
    members = db.execute('''
        SELECT pm.*, u.full_name, u.username, u.email
        FROM project_members pm
        JOIN users u ON pm.user_id = u.id
        WHERE pm.project_id = ?
        ORDER BY pm.joined_at
    ''', (project_id,)).fetchall()
    
    # Get all users for adding members (exclude current members and owner)
    member_ids = [m['user_id'] for m in members] + [project['owner_id']]
    placeholders = ','.join('?' * len(member_ids))
    available_users = db.execute(f'''
        SELECT id, full_name, username, email
        FROM users
        WHERE id NOT IN ({placeholders})
        ORDER BY full_name
    ''', member_ids).fetchall()
    
    db.close()
    
    return render_template('project_detail.html',
                         project=project,
                         tasks=tasks_with_assignees,
                         documents=documents,
                         members=members,
                         available_users=available_users,
                         is_owner=is_owner,
                         user_role=member['role'] if member else 'owner')

@app.route('/projects/<int:project_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_project(project_id):
    """Edit project details"""
    db = get_db()
    project = db.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()
    
    if not project:
        db.close()
        flash('Projekt nebol nájdený.', 'danger')
        return redirect(url_for('dashboard'))
    
    # Only owner can edit
    if project['owner_id'] != session['user_id']:
        db.close()
        flash('Iba vlastník môže upravovať projekt.', 'danger')
        return redirect(url_for('project_detail', project_id=project_id))
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        status = request.form.get('status', 'active')
        
        if not name or len(name) < 3:
            flash('Názov projektu musí mať aspoň 3 znaky.', 'danger')
            return render_template('project_edit.html', project=project)
        
        try:
            db.execute(
                '''UPDATE projects 
                   SET name = ?, description = ?, status = ?
                   WHERE id = ?''',
                (name, description, status, project_id)
            )
            db.commit()
            
            # Log the action
            db.execute(
                '''INSERT INTO audit_logs (user_id, action, entity_type, entity_id, details, created_at)
                   VALUES (?, 'update', 'project', ?, ?, ?)''',
                (session['user_id'], project_id, f'Updated project: {name}', datetime.now())
            )
            db.commit()
            
            flash('Projekt bol úspešne aktualizovaný!', 'success')
            return redirect(url_for('project_detail', project_id=project_id))
        except Exception as e:
            db.rollback()
            flash('Nastala chyba pri aktualizácii projektu.', 'danger')
            print(f"Project update error: {e}")
        finally:
            db.close()
    else:
        db.close()
    
    return render_template('project_edit.html', project=project)

@app.route('/projects/<int:project_id>/members/add', methods=['POST'])
@login_required
def add_project_member(project_id):
    """Add a member to the project"""
    db = get_db()
    project = db.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()
    
    if not project or project['owner_id'] != session['user_id']:
        db.close()
        flash('Nemáte oprávnenie pridávať členov.', 'danger')
        return redirect(url_for('dashboard'))
    
    user_id = request.form.get('user_id', type=int)
    role = request.form.get('role', 'reader')
    
    if not user_id or role not in ['manager', 'contributor', 'reader']:
        db.close()
        flash('Neplatné údaje.', 'danger')
        return redirect(url_for('project_detail', project_id=project_id))
    
    try:
        db.execute(
            '''INSERT INTO project_members (project_id, user_id, role, joined_at)
               VALUES (?, ?, ?, ?)''',
            (project_id, user_id, role, datetime.now())
        )
        db.commit()
        
        user = db.execute('SELECT full_name FROM users WHERE id = ?', (user_id,)).fetchone()
        flash(f'Člen {user["full_name"]} bol pridaný do projektu!', 'success')
    except Exception as e:
        db.rollback()
        flash('Člen už je v projekte alebo nastala chyba.', 'danger')
        print(f"Add member error: {e}")
    finally:
        db.close()
    
    return redirect(url_for('project_detail', project_id=project_id))

@app.route('/projects/<int:project_id>/members/<int:member_id>/remove', methods=['POST'])
@login_required
def remove_project_member(project_id, member_id):
    """Remove a member from the project"""
    db = get_db()
    project = db.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()
    
    if not project or project['owner_id'] != session['user_id']:
        db.close()
        flash('Nemáte oprávnenie odstraňovať členov.', 'danger')
        return redirect(url_for('dashboard'))
    
    try:
        member = db.execute('SELECT * FROM project_members WHERE id = ?', (member_id,)).fetchone()
        user = db.execute('SELECT full_name FROM users WHERE id = ?', (member['user_id'],)).fetchone()
        
        db.execute('DELETE FROM project_members WHERE id = ? AND project_id = ?', 
                  (member_id, project_id))
        db.commit()
        
        # Log the action
        db.execute(
            '''INSERT INTO audit_logs (user_id, action, entity_type, entity_id, details, created_at)
               VALUES (?, 'remove_member', 'project', ?, ?, ?)''',
            (session['user_id'], project_id, f'Removed member {user["full_name"]} from project', datetime.now())
        )
        db.commit()
        
        flash(f'Člen {user["full_name"]} bol odstránený z projektu.', 'success')
    except Exception as e:
        db.rollback()
        flash('Nastala chyba pri odstraňovaní člena.', 'danger')
        print(f"Remove member error: {e}")
    finally:
        db.close()
    
    return redirect(url_for('project_detail', project_id=project_id))

@app.route('/projects/<int:project_id>/members/<int:member_id>/role', methods=['POST'])
@login_required
def change_member_role(project_id, member_id):
    """Change a member's role in the project"""
    db = get_db()
    project = db.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()
    
    if not project or project['owner_id'] != session['user_id']:
        db.close()
        flash('Nemáte oprávnenie meniť role členov.', 'danger')
        return redirect(url_for('dashboard'))
    
    new_role = request.form.get('role', '')
    
    if new_role not in ['manager', 'contributor', 'reader']:
        db.close()
        flash('Neplatná rola.', 'danger')
        return redirect(url_for('project_detail', project_id=project_id))
    
    try:
        member = db.execute('SELECT * FROM project_members WHERE id = ?', (member_id,)).fetchone()
        user = db.execute('SELECT full_name FROM users WHERE id = ?', (member['user_id'],)).fetchone()
        
        db.execute('UPDATE project_members SET role = ? WHERE id = ? AND project_id = ?', 
                  (new_role, member_id, project_id))
        db.commit()
        
        # Log the action
        db.execute(
            '''INSERT INTO audit_logs (user_id, action, entity_type, entity_id, details, created_at)
               VALUES (?, 'change_role', 'project', ?, ?, ?)''',
            (session['user_id'], project_id, f'Changed role of {user["full_name"]} to {new_role}', datetime.now())
        )
        db.commit()
        
        flash(f'Rola člena {user["full_name"]} bola zmenená na {new_role}.', 'success')
    except Exception as e:
        db.rollback()
        flash('Nastala chyba pri zmene role.', 'danger')
        print(f"Change role error: {e}")
    finally:
        db.close()
    
    return redirect(url_for('project_detail', project_id=project_id))

@app.route('/projects/<int:project_id>/activity')
@login_required
def project_activity(project_id):
    """Get project activity feed"""
    db = get_db()
    
    # Check project access
    project = db.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()
    if not project:
        db.close()
        flash('Projekt nebol nájdený.', 'danger')
        return redirect(url_for('dashboard'))
    
    # Check if user has access
    is_owner = project['owner_id'] == session['user_id']
    member = db.execute(
        'SELECT * FROM project_members WHERE project_id = ? AND user_id = ?',
        (project_id, session['user_id'])
    ).fetchone()
    
    if not is_owner and not member:
        db.close()
        flash('Nemáte oprávnenie k tomuto projektu.', 'danger')
        return redirect(url_for('dashboard'))
    
    # Get activity logs for this project
    activities = db.execute('''
        SELECT al.*, u.full_name, u.username
        FROM audit_logs al
        LEFT JOIN users u ON al.user_id = u.id
        WHERE al.entity_type = 'project' AND al.entity_id = ?
           OR (al.entity_type = 'task' AND al.entity_id IN 
               (SELECT id FROM tasks WHERE project_id = ?))
           OR (al.entity_type = 'document' AND al.entity_id IN 
               (SELECT id FROM documents WHERE project_id = ?))
        ORDER BY al.created_at DESC
        LIMIT 50
    ''', (project_id, project_id, project_id)).fetchall()
    
    db.close()
    
    return render_template('project_activity.html', 
                         project=project, 
                         activities=activities,
                         is_owner=is_owner)

@app.route('/projects/<int:project_id>/statistics')
@login_required
def project_statistics(project_id):
    """Get project statistics and metrics"""
    db = get_db()
    
    # Check project access
    project = db.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()
    if not project:
        db.close()
        flash('Projekt nebol nájdený.', 'danger')
        return redirect(url_for('dashboard'))
    
    # Check if user has access
    is_owner = project['owner_id'] == session['user_id']
    member = db.execute(
        'SELECT * FROM project_members WHERE project_id = ? AND user_id = ?',
        (project_id, session['user_id'])
    ).fetchone()
    
    if not is_owner and not member:
        db.close()
        flash('Nemáte oprávnenie k tomuto projektu.', 'danger')
        return redirect(url_for('dashboard'))
    
    # Calculate statistics
    stats = {}
    
    # Task statistics
    stats['total_tasks'] = db.execute(
        'SELECT COUNT(*) as count FROM tasks WHERE project_id = ?', 
        (project_id,)
    ).fetchone()['count']
    
    stats['tasks_by_status'] = {}
    for row in db.execute('''
        SELECT status, COUNT(*) as count 
        FROM tasks 
        WHERE project_id = ? 
        GROUP BY status
    ''', (project_id,)):
        stats['tasks_by_status'][row['status']] = row['count']
    
    stats['tasks_by_priority'] = {}
    for row in db.execute('''
        SELECT priority, COUNT(*) as count 
        FROM tasks 
        WHERE project_id = ? 
        GROUP BY priority
    ''', (project_id,)):
        stats['tasks_by_priority'][row['priority']] = row['count']
    
    # Completion rate
    completed = stats['tasks_by_status'].get('done', 0)
    stats['completion_rate'] = round((completed / stats['total_tasks'] * 100) if stats['total_tasks'] > 0 else 0, 1)
    
    # Document statistics
    stats['total_documents'] = db.execute(
        'SELECT COUNT(*) as count FROM documents WHERE project_id = ?', 
        (project_id,)
    ).fetchone()['count']
    
    stats['total_document_size'] = db.execute(
        'SELECT COALESCE(SUM(file_size), 0) as size FROM documents WHERE project_id = ?', 
        (project_id,)
    ).fetchone()['size']
    
    # Member statistics
    stats['total_members'] = db.execute(
        'SELECT COUNT(*) as count FROM project_members WHERE project_id = ?', 
        (project_id,)
    ).fetchone()['count'] + 1  # +1 for owner
    
    stats['members_by_role'] = {'owner': 1}
    for row in db.execute('''
        SELECT role, COUNT(*) as count 
        FROM project_members 
        WHERE project_id = ? 
        GROUP BY role
    ''', (project_id,)):
        stats['members_by_role'][row['role']] = row['count']
    
    # Task assignment statistics
    stats['assigned_tasks'] = db.execute(
        'SELECT COUNT(*) as count FROM tasks WHERE project_id = ? AND assignee_id IS NOT NULL', 
        (project_id,)
    ).fetchone()['count']
    
    stats['unassigned_tasks'] = stats['total_tasks'] - stats['assigned_tasks']
    
    # Overdue tasks (tasks with due_date in the past and not done)
    stats['overdue_tasks'] = db.execute(
        '''SELECT COUNT(*) as count FROM tasks 
           WHERE project_id = ? AND status != 'done' 
           AND due_date < datetime('now')''', 
        (project_id,)
    ).fetchone()['count']
    
    # Most active contributors
    stats['top_contributors'] = db.execute('''
        SELECT u.full_name, u.username, COUNT(*) as task_count
        FROM tasks t
        JOIN users u ON t.assignee_id = u.id
        WHERE t.project_id = ?
        GROUP BY u.id
        ORDER BY task_count DESC
        LIMIT 5
    ''', (project_id,)).fetchall()
    
    # Recent activity count
    stats['activity_last_7_days'] = db.execute('''
        SELECT COUNT(*) as count
        FROM audit_logs
        WHERE (entity_type = 'project' AND entity_id = ?)
           OR (entity_type = 'task' AND entity_id IN 
               (SELECT id FROM tasks WHERE project_id = ?))
           OR (entity_type = 'document' AND entity_id IN 
               (SELECT id FROM documents WHERE project_id = ?))
        AND created_at > datetime('now', '-7 days')
    ''', (project_id, project_id, project_id)).fetchone()['count']
    
    db.close()
    
    return render_template('project_statistics.html', 
                         project=project, 
                         stats=stats,
                         is_owner=is_owner)

@app.route('/projects/<int:project_id>/archive', methods=['POST'])
@login_required
def archive_project(project_id):
    """Archive a project"""
    db = get_db()
    project = db.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()
    
    if not project or project['owner_id'] != session['user_id']:
        db.close()
        flash('Nemáte oprávnenie archivovať tento projekt.', 'danger')
        return redirect(url_for('dashboard'))
    
    try:
        db.execute('UPDATE projects SET status = ? WHERE id = ?', ('archived', project_id))
        db.commit()
        
        # Log the action
        db.execute(
            '''INSERT INTO audit_logs (user_id, action, entity_type, entity_id, details, created_at)
               VALUES (?, 'archive', 'project', ?, ?, ?)''',
            (session['user_id'], project_id, f'Archived project: {project["name"]}', datetime.now())
        )
        db.commit()
        
        flash(f'Projekt "{project["name"]}" bol archivovaný.', 'success')
    except Exception as e:
        db.rollback()
        flash('Nastala chyba pri archivácii projektu.', 'danger')
        print(f"Archive project error: {e}")
    finally:
        db.close()
    
    return redirect(url_for('dashboard'))

@app.route('/projects/<int:project_id>/restore', methods=['POST'])
@login_required
def restore_project(project_id):
    """Restore an archived project"""
    db = get_db()
    project = db.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()
    
    if not project or project['owner_id'] != session['user_id']:
        db.close()
        flash('Nemáte oprávnenie obnoviť tento projekt.', 'danger')
        return redirect(url_for('dashboard'))
    
    try:
        db.execute('UPDATE projects SET status = ? WHERE id = ?', ('active', project_id))
        db.commit()
        
        # Log the action
        db.execute(
            '''INSERT INTO audit_logs (user_id, action, entity_type, entity_id, details, created_at)
               VALUES (?, 'restore', 'project', ?, ?, ?)''',
            (session['user_id'], project_id, f'Restored project: {project["name"]}', datetime.now())
        )
        db.commit()
        
        flash(f'Projekt "{project["name"]}" bol obnovený.', 'success')
    except Exception as e:
        db.rollback()
        flash('Nastala chyba pri obnove projektu.', 'danger')
        print(f"Restore project error: {e}")
    finally:
        db.close()
    
    return redirect(url_for('project_detail', project_id=project_id))

@app.route('/projects/<int:project_id>/delete', methods=['POST'])
@login_required
def delete_project(project_id):
    """Delete a project"""
    db = get_db()
    project = db.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()
    
    if not project or project['owner_id'] != session['user_id']:
        db.close()
        flash('Nemáte oprávnenie vymazať tento projekt.', 'danger')
        return redirect(url_for('dashboard'))
    
    try:
        # Log before deletion
        db.execute(
            '''INSERT INTO audit_logs (user_id, action, entity_type, entity_id, details, created_at)
               VALUES (?, 'delete', 'project', ?, ?, ?)''',
            (session['user_id'], project_id, f'Deleted project: {project["name"]}', datetime.now())
        )
        db.commit()
        
        # Delete project (cascade will handle related records)
        db.execute('DELETE FROM projects WHERE id = ?', (project_id,))
        db.commit()
        
        flash(f'Projekt "{project["name"]}" bol vymazaný.', 'success')
    except Exception as e:
        db.rollback()
        flash('Nastala chyba pri mazaní projektu.', 'danger')
        print(f"Delete project error: {e}")
    finally:
        db.close()
    
    return redirect(url_for('dashboard'))

# Task Management Routes
@app.route('/projects/<int:project_id>/tasks/create', methods=['POST'])
@login_required
def create_task(project_id):
    """Create a new task"""
    db = get_db()
    
    # Check project access
    project = db.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()
    if not project:
        db.close()
        flash('Projekt nebol nájdený.', 'danger')
        return redirect(url_for('dashboard'))
    
    # Check if user has access
    is_owner = project['owner_id'] == session['user_id']
    member = db.execute(
        'SELECT * FROM project_members WHERE project_id = ? AND user_id = ?',
        (project_id, session['user_id'])
    ).fetchone()
    
    if not is_owner and not (member and member['role'] in ['manager', 'contributor']):
        db.close()
        flash('Nemáte oprávnenie vytvárať úlohy.', 'danger')
        return redirect(url_for('project_detail', project_id=project_id))
    
    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    priority = request.form.get('priority', 'medium')
    assignee_ids = request.form.getlist('assignee_ids')  # Get multiple assignees
    due_date = request.form.get('due_date', '').strip()
    
    if not title or len(title) < 3:
        flash('Názov úlohy musí mať aspoň 3 znaky.', 'danger')
        db.close()
        return redirect(url_for('project_detail', project_id=project_id))
    
    if priority not in ['low', 'medium', 'high', 'urgent']:
        priority = 'medium'
    
    try:
        # Create the task (keep assignee_id as first assignee for backward compatibility)
        first_assignee = int(assignee_ids[0]) if assignee_ids and assignee_ids[0] else None
        cursor = db.execute(
            '''INSERT INTO tasks (project_id, title, description, status, priority, 
                                 assignee_id, created_by, due_date, created_at)
               VALUES (?, ?, ?, 'todo', ?, ?, ?, ?, ?)''',
            (project_id, title, description, priority, first_assignee, 
             session['user_id'], due_date if due_date else None, datetime.now())
        )
        task_id = cursor.lastrowid
        
        # Add all assignees to task_assignees table
        if assignee_ids:
            for assignee_id in assignee_ids:
                if assignee_id:  # Skip empty values
                    db.execute(
                        '''INSERT OR IGNORE INTO task_assignees (task_id, user_id, assigned_at)
                           VALUES (?, ?, ?)''',
                        (task_id, int(assignee_id), datetime.now())
                    )
        
        db.commit()
        flash('Úloha bola úspešne vytvorená!', 'success')
    except Exception as e:
        db.rollback()
        flash('Nastala chyba pri vytváraní úlohy.', 'danger')
        print(f"Create task error: {e}")
    finally:
        db.close()
    
    return redirect(url_for('project_detail', project_id=project_id))

@app.route('/projects/<int:project_id>/tasks/<int:task_id>/edit', methods=['POST'])
@login_required
def edit_task(project_id, task_id):
    """Edit a task"""
    db = get_db()
    
    # Get task and check access
    task = db.execute('''
        SELECT t.*, p.owner_id
        FROM tasks t
        JOIN projects p ON t.project_id = p.id
        WHERE t.id = ? AND t.project_id = ?
    ''', (task_id, project_id)).fetchone()
    
    if not task:
        db.close()
        flash('Úloha nebola nájdená.', 'danger')
        return redirect(url_for('dashboard'))
    
    # Check permissions
    is_owner = task['owner_id'] == session['user_id']
    member = db.execute(
        'SELECT * FROM project_members WHERE project_id = ? AND user_id = ?',
        (project_id, session['user_id'])
    ).fetchone()
    
    if not is_owner and not (member and member['role'] in ['manager', 'contributor']):
        db.close()
        flash('Nemáte oprávnenie upravovať úlohy.', 'danger')
        return redirect(url_for('project_detail', project_id=project_id))
    
    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    status = request.form.get('status', 'todo')
    priority = request.form.get('priority', 'medium')
    assignee_ids = request.form.getlist('assignee_ids')  # Get multiple assignees
    due_date = request.form.get('due_date', '').strip()
    
    if not title or len(title) < 3:
        flash('Názov úlohy musí mať aspoň 3 znaky.', 'danger')
        db.close()
        return redirect(url_for('project_detail', project_id=project_id))
    
    if status not in ['todo', 'in_progress', 'review', 'done']:
        status = task['status']
    
    if priority not in ['low', 'medium', 'high', 'urgent']:
        priority = 'medium'
    
    try:
        # Update the task (keep assignee_id as first assignee for backward compatibility)
        first_assignee = int(assignee_ids[0]) if assignee_ids and assignee_ids[0] else None
        db.execute(
            '''UPDATE tasks 
               SET title = ?, description = ?, status = ?, priority = ?, 
                   assignee_id = ?, due_date = ?
               WHERE id = ?''',
            (title, description, status, priority, first_assignee, 
             due_date if due_date else None, task_id)
        )
        
        # Update assignees: remove all existing and add new ones
        db.execute('DELETE FROM task_assignees WHERE task_id = ?', (task_id,))
        
        if assignee_ids:
            for assignee_id in assignee_ids:
                if assignee_id:  # Skip empty values
                    db.execute(
                        '''INSERT OR IGNORE INTO task_assignees (task_id, user_id, assigned_at)
                           VALUES (?, ?, ?)''',
                        (task_id, int(assignee_id), datetime.now())
                    )
        
        # Handle checklist data
        checklist_data = request.form.get('checklist_data', '[]')
        print(f"DEBUG: Checklist data received: {checklist_data}")
        if checklist_data and checklist_data != '[]':
            try:
                items = json.loads(checklist_data)
                print(f"DEBUG: Parsed {len(items)} checklist items")
                
                # Delete items marked for deletion
                for item in items:
                    if item.get('is_deleted') and not str(item['id']).startswith('temp_'):
                        db.execute('DELETE FROM task_checklist_items WHERE id = ? AND task_id = ?', 
                                 (item['id'], task_id))
                
                # Update or insert items
                position = 0
                for item in items:
                    if item.get('is_deleted'):
                        continue
                        
                    if str(item['id']).startswith('temp_'):
                        # New item
                        db.execute('''
                            INSERT INTO task_checklist_items 
                            (task_id, content, is_completed, position, created_by)
                            VALUES (?, ?, ?, ?, ?)
                        ''', (task_id, item['content'], 1 if item['is_completed'] else 0, 
                              position, session['user_id']))
                    else:
                        # Existing item
                        db.execute('''
                            UPDATE task_checklist_items
                            SET content = ?, is_completed = ?, position = ?
                            WHERE id = ? AND task_id = ?
                        ''', (item['content'], 1 if item['is_completed'] else 0, 
                              position, item['id'], task_id))
                    
                    position += 1
            except json.JSONDecodeError as je:
                print(f"DEBUG: JSON decode error: {je}")
                print(f"DEBUG: Checklist data was: {checklist_data}")
            except Exception as ce:
                print(f"DEBUG: Checklist processing error: {ce}")
                import traceback
                traceback.print_exc()
        
        db.commit()
        flash('Úloha bola úspešne aktualizovaná!', 'success')
    except Exception as e:
        db.rollback()
        flash('Nastala chyba pri aktualizácii úlohy.', 'danger')
        print(f"Edit task error: {e}")
    finally:
        db.close()
    
    return redirect(url_for('project_detail', project_id=project_id))

@app.route('/projects/<int:project_id>/tasks/<int:task_id>/status', methods=['POST'])
@login_required
def update_task_status(project_id, task_id):
    """Update task status (for drag & drop or quick status change)"""
    db = get_db()
    
    # Get task and check access
    task = db.execute('''
        SELECT t.*, p.owner_id
        FROM tasks t
        JOIN projects p ON t.project_id = p.id
        WHERE t.id = ? AND t.project_id = ?
    ''', (task_id, project_id)).fetchone()
    
    if not task:
        db.close()
        return {'error': 'Task not found'}, 404
    
    # Check permissions
    is_owner = task['owner_id'] == session['user_id']
    member = db.execute(
        'SELECT * FROM project_members WHERE project_id = ? AND user_id = ?',
        (project_id, session['user_id'])
    ).fetchone()
    
    if not is_owner and not (member and member['role'] in ['manager', 'contributor']):
        db.close()
        return {'error': 'Unauthorized'}, 403
    
    new_status = request.form.get('status', '')
    
    if new_status not in ['todo', 'in_progress', 'review', 'done']:
        db.close()
        return {'error': 'Invalid status'}, 400
    
    try:
        db.execute('UPDATE tasks SET status = ? WHERE id = ?', (new_status, task_id))
        db.commit()
        db.close()
        return {'success': True, 'status': new_status}, 200
    except Exception as e:
        db.rollback()
        db.close()
        print(f"Update task status error: {e}")
        return {'error': 'Database error'}, 500

@app.route('/projects/<int:project_id>/tasks/<int:task_id>/delete', methods=['POST'])
@login_required
def delete_task(project_id, task_id):
    """Delete a task"""
    db = get_db()
    
    # Get task and check access
    task = db.execute('''
        SELECT t.*, p.owner_id
        FROM tasks t
        JOIN projects p ON t.project_id = p.id
        WHERE t.id = ? AND t.project_id = ?
    ''', (task_id, project_id)).fetchone()
    
    if not task:
        db.close()
        flash('Úloha nebola nájdená.', 'danger')
        return redirect(url_for('dashboard'))
    
    # Check permissions (only owner or managers can delete)
    is_owner = task['owner_id'] == session['user_id']
    member = db.execute(
        'SELECT * FROM project_members WHERE project_id = ? AND user_id = ?',
        (project_id, session['user_id'])
    ).fetchone()
    
    if not is_owner and not (member and member['role'] == 'manager'):
        db.close()
        flash('Nemáte oprávnenie vymazať túto úlohu.', 'danger')
        return redirect(url_for('project_detail', project_id=project_id))
    
    try:
        db.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
        db.commit()
        flash('Úloha bola vymazaná.', 'success')
    except Exception as e:
        db.rollback()
        flash('Nastala chyba pri mazaní úlohy.', 'danger')
        print(f"Delete task error: {e}")
    finally:
        db.close()
    
    return redirect(url_for('project_detail', project_id=project_id))

@app.route('/projects/<int:project_id>/tasks', methods=['GET'])
@login_required
def list_tasks(project_id):
    """List tasks with optional filters"""
    db = get_db()
    
    # Check project access
    project = db.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()
    if not project:
        db.close()
        return {'error': 'Project not found'}, 404
    
    # Check if user has access
    is_owner = project['owner_id'] == session['user_id']
    member = db.execute(
        'SELECT * FROM project_members WHERE project_id = ? AND user_id = ?',
        (project_id, session['user_id'])
    ).fetchone()
    
    if not is_owner and not member:
        db.close()
        return {'error': 'Access denied'}, 403
    
    # Get filter parameters
    status = request.args.get('status')
    assignee_id = request.args.get('assignee_id', type=int)
    priority = request.args.get('priority')
    search = request.args.get('search', '').strip()
    
    # Build query
    query = '''
        SELECT t.*, u.full_name as assignee_name, c.full_name as creator_name
        FROM tasks t
        LEFT JOIN users u ON t.assignee_id = u.id
        LEFT JOIN users c ON t.created_by = c.id
        WHERE t.project_id = ?
    '''
    params = [project_id]
    
    # Apply filters
    if status:
        query += ' AND t.status = ?'
        params.append(status)
    
    if assignee_id:
        query += ' AND t.assignee_id = ?'
        params.append(assignee_id)
    
    if priority:
        query += ' AND t.priority = ?'
        params.append(priority)
    
    if search:
        # Use FTS for search
        task_ids = db.execute(
            'SELECT rowid FROM tasks_fts WHERE tasks_fts MATCH ?',
            (search,)
        ).fetchall()
        if task_ids:
            id_list = ','.join(str(row['rowid']) for row in task_ids)
            query += f' AND t.id IN ({id_list})'
        else:
            # No results
            db.close()
            return {'tasks': []}, 200
    
    query += ' ORDER BY t.position, t.created_at DESC'
    
    tasks = db.execute(query, params).fetchall()
    
    # Convert to dict
    tasks_list = []
    for task in tasks:
        task_dict = dict(task)
        
        # Get assignees
        assignees = db.execute('''
            SELECT u.id, u.full_name
            FROM task_assignees ta
            JOIN users u ON ta.user_id = u.id
            WHERE ta.task_id = ?
        ''', (task['id'],)).fetchall()
        task_dict['assignees'] = [dict(a) for a in assignees]
        
        # Get comment count
        comment_count = db.execute(
            'SELECT COUNT(*) as count FROM task_comments WHERE task_id = ?',
            (task['id'],)
        ).fetchone()['count']
        task_dict['comment_count'] = comment_count
        
        tasks_list.append(task_dict)
    
    db.close()
    return {'tasks': tasks_list}, 200

@app.route('/projects/<int:project_id>/tasks/<int:task_id>/reorder', methods=['POST'])
@login_required
def reorder_task(project_id, task_id):
    """Reorder task position (for kanban drag & drop)"""
    db = get_db()
    
    # Get task and check access
    task = db.execute('''
        SELECT t.*, p.owner_id
        FROM tasks t
        JOIN projects p ON t.project_id = p.id
        WHERE t.id = ? AND t.project_id = ?
    ''', (task_id, project_id)).fetchone()
    
    if not task:
        db.close()
        return {'error': 'Task not found'}, 404
    
    # Check permissions
    is_owner = task['owner_id'] == session['user_id']
    member = db.execute(
        'SELECT * FROM project_members WHERE project_id = ? AND user_id = ?',
        (project_id, session['user_id'])
    ).fetchone()
    
    if not is_owner and not (member and member['role'] in ['manager', 'contributor']):
        db.close()
        return {'error': 'Unauthorized'}, 403
    
    # Get new position and status
    new_position = request.form.get('position', type=int)
    new_status = request.form.get('status')
    
    if new_position is None:
        db.close()
        return {'error': 'Position is required'}, 400
    
    try:
        # Update task position and optionally status
        if new_status and new_status in ['todo', 'in_progress', 'review', 'done']:
            db.execute(
                'UPDATE tasks SET position = ?, status = ? WHERE id = ?',
                (new_position, new_status, task_id)
            )
        else:
            db.execute(
                'UPDATE tasks SET position = ? WHERE id = ?',
                (new_position, task_id)
            )
        
        db.commit()
        db.close()
        return {'success': True}, 200
    except Exception as e:
        db.rollback()
        db.close()
        print(f"Reorder task error: {e}")
        return {'error': 'Database error'}, 500

@app.route('/projects/<int:project_id>/tasks/<int:task_id>/comments', methods=['GET', 'POST'])
@login_required
def task_comments(project_id, task_id):
    """Get or add task comments"""
    db = get_db()
    
    # Get task and check access
    task = db.execute('''
        SELECT t.*, p.owner_id
        FROM tasks t
        JOIN projects p ON t.project_id = p.id
        WHERE t.id = ? AND t.project_id = ?
    ''', (task_id, project_id)).fetchone()
    
    if not task:
        db.close()
        return {'error': 'Task not found'}, 404
    
    # Check permissions
    is_owner = task['owner_id'] == session['user_id']
    member = db.execute(
        'SELECT * FROM project_members WHERE project_id = ? AND user_id = ?',
        (project_id, session['user_id'])
    ).fetchone()
    
    if not is_owner and not member:
        db.close()
        return {'error': 'Access denied'}, 403
    
    if request.method == 'POST':
        # Add comment
        content = request.form.get('content', '').strip()
        
        if not content:
            db.close()
            flash('Komentár nemôže byť prázdny.', 'danger')
            return redirect(url_for('project_detail', project_id=project_id))
        
        try:
            db.execute(
                '''INSERT INTO task_comments (task_id, user_id, content, created_at)
                   VALUES (?, ?, ?, ?)''',
                (task_id, session['user_id'], content, datetime.now())
            )
            db.commit()
            
            # Log the action
            db.execute(
                '''INSERT INTO audit_logs (user_id, action, entity_type, entity_id, details, created_at)
                   VALUES (?, 'comment', 'task', ?, ?, ?)''',
                (session['user_id'], task_id, f'Added comment to task: {task["title"]}', datetime.now())
            )
            db.commit()
            
            flash('Komentár bol pridaný.', 'success')
        except Exception as e:
            db.rollback()
            flash('Nastala chyba pri pridávaní komentára.', 'danger')
            print(f"Add comment error: {e}")
        finally:
            db.close()
        
        return redirect(url_for('project_detail', project_id=project_id))
    
    else:
        # Get comments
        comments = db.execute('''
            SELECT tc.*, u.full_name, u.username
            FROM task_comments tc
            JOIN users u ON tc.user_id = u.id
            WHERE tc.task_id = ?
            ORDER BY tc.created_at ASC
        ''', (task_id,)).fetchall()
        
        db.close()
        return {'comments': [dict(c) for c in comments]}, 200

@app.route('/projects/<int:project_id>/tasks/<int:task_id>/comments/<int:comment_id>/delete', methods=['POST'])
@login_required
def delete_task_comment(project_id, task_id, comment_id):
    """Delete a task comment"""
    db = get_db()
    
    # Get comment
    comment = db.execute(
        'SELECT * FROM task_comments WHERE id = ? AND task_id = ?',
        (comment_id, task_id)
    ).fetchone()
    
    if not comment:
        db.close()
        flash('Komentár nebol nájdený.', 'danger')
        return redirect(url_for('project_detail', project_id=project_id))
    
    # Check if user is comment author or project owner
    task = db.execute('''
        SELECT t.*, p.owner_id
        FROM tasks t
        JOIN projects p ON t.project_id = p.id
        WHERE t.id = ?
    ''', (task_id,)).fetchone()
    
    is_owner = task['owner_id'] == session['user_id']
    is_author = comment['user_id'] == session['user_id']
    
    if not is_owner and not is_author:
        db.close()
        flash('Nemáte oprávnenie vymazať tento komentár.', 'danger')
        return redirect(url_for('project_detail', project_id=project_id))
    
    try:
        db.execute('DELETE FROM task_comments WHERE id = ?', (comment_id,))
        db.commit()
        flash('Komentár bol vymazaný.', 'success')
    except Exception as e:
        db.rollback()
        flash('Nastala chyba pri mazaní komentára.', 'danger')
        print(f"Delete comment error: {e}")
    finally:
        db.close()
    
    return redirect(url_for('project_detail', project_id=project_id))

@app.route('/projects/<int:project_id>/tasks/search', methods=['GET'])
@login_required
def search_tasks(project_id):
    """Search tasks using FTS"""
    db = get_db()
    
    # Check project access
    project = db.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()
    if not project:
        db.close()
        return {'error': 'Project not found'}, 404
    
    # Check if user has access
    is_owner = project['owner_id'] == session['user_id']
    member = db.execute(
        'SELECT * FROM project_members WHERE project_id = ? AND user_id = ?',
        (project_id, session['user_id'])
    ).fetchone()
    
    if not is_owner and not member:
        db.close()
        return {'error': 'Access denied'}, 403
    
    query = request.args.get('q', '').strip()
    
    if not query:
        db.close()
        return {'tasks': []}, 200
    
    try:
        # Use FTS5 for full-text search
        results = db.execute('''
            SELECT t.*, u.full_name as assignee_name,
                   snippet(tasks_fts, 0, '<mark>', '</mark>', '...', 30) as title_snippet,
                   snippet(tasks_fts, 1, '<mark>', '</mark>', '...', 50) as description_snippet
            FROM tasks_fts
            JOIN tasks t ON tasks_fts.rowid = t.id
            LEFT JOIN users u ON t.assignee_id = u.id
            WHERE tasks_fts MATCH ? AND t.project_id = ?
            ORDER BY rank
            LIMIT 50
        ''', (query, project_id)).fetchall()
        
        tasks_list = []
        for task in results:
            task_dict = dict(task)
            
            # Get assignees
            assignees = db.execute('''
                SELECT u.id, u.full_name
                FROM task_assignees ta
                JOIN users u ON ta.user_id = u.id
                WHERE ta.task_id = ?
            ''', (task['id'],)).fetchall()
            task_dict['assignees'] = [dict(a) for a in assignees]
            
            tasks_list.append(task_dict)
        
        db.close()
        return {'tasks': tasks_list, 'query': query}, 200
        
    except Exception as e:
        db.close()
        print(f"Search error: {e}")
        return {'error': 'Search failed', 'details': str(e)}, 500

# User Settings Routes
@app.route('/settings')
@login_required
def settings():
    """User settings page"""
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    db.close()
    return render_template('settings.html', user=user)

@app.route('/settings/profile', methods=['POST'])
@login_required
def update_profile():
    """Update user profile"""
    db = get_db()
    
    full_name = request.form.get('full_name', '').strip()
    email = request.form.get('email', '').strip()
    avatar_url = request.form.get('avatar_url', '').strip()
    
    # Validation
    if not full_name or len(full_name) < 2:
        flash('Meno musí mať aspoň 2 znaky.', 'danger')
        return redirect(url_for('settings'))
    
    if not email or '@' not in email:
        flash('Zadajte platnú emailovú adresu.', 'danger')
        return redirect(url_for('settings'))
    
    # Check if email is already used by another user
    existing = db.execute(
        'SELECT id FROM users WHERE email = ? AND id != ?',
        (email, session['user_id'])
    ).fetchone()
    
    if existing:
        db.close()
        flash('Tento email už používa iný účet.', 'danger')
        return redirect(url_for('settings'))
    
    try:
        db.execute(
            '''UPDATE users 
               SET full_name = ?, email = ?, avatar_url = ?
               WHERE id = ?''',
            (full_name, email, avatar_url if avatar_url else None, session['user_id'])
        )
        db.commit()
        
        # Update session
        session['full_name'] = full_name
        
        flash('Profil bol úspešne aktualizovaný!', 'success')
    except Exception as e:
        db.rollback()
        flash('Nastala chyba pri aktualizácii profilu.', 'danger')
        print(f"Update profile error: {e}")
    finally:
        db.close()
    
    return redirect(url_for('settings'))

@app.route('/settings/preferences', methods=['POST'])
@login_required
def update_preferences():
    """Update user preferences"""
    theme = request.form.get('theme', 'light')
    language = request.form.get('language', 'sk')
    compact_view = request.form.get('compact_view') == '1'
    
    # Store in session
    session['theme'] = theme
    session['language'] = language
    session['compact_view'] = compact_view
    
    # Store notification preferences
    session['notify_task_assigned'] = request.form.get('notify_task_assigned') == '1'
    session['notify_task_due'] = request.form.get('notify_task_due') == '1'
    session['notify_mentions'] = request.form.get('notify_mentions') == '1'
    session['notify_project_updates'] = request.form.get('notify_project_updates') == '1'
    
    flash('Predvoľby boli uložené!', 'success')
    return redirect(url_for('settings'))

@app.route('/settings/password', methods=['POST'])
@login_required
def change_password():
    """Change user password"""
    db = get_db()
    
    current_password = request.form.get('current_password', '')
    new_password = request.form.get('new_password', '')
    confirm_password = request.form.get('confirm_password', '')
    
    # Validation
    if not current_password or not new_password or not confirm_password:
        flash('Vyplňte všetky polia.', 'danger')
        return redirect(url_for('settings'))
    
    if new_password != confirm_password:
        flash('Nové heslá sa nezhodujú.', 'danger')
        return redirect(url_for('settings'))
    
    if len(new_password) < 6:
        flash('Nové heslo musí mať aspoň 6 znakov.', 'danger')
        return redirect(url_for('settings'))
    
    # Get user
    user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    
    # Verify current password
    if not check_password_hash(user['password_hash'], current_password):
        db.close()
        flash('Aktuálne heslo je nesprávne.', 'danger')
        return redirect(url_for('settings'))
    
    try:
        # Update password
        password_hash = generate_password_hash(new_password, method=HASH_METHOD)
        db.execute(
            'UPDATE users SET password_hash = ? WHERE id = ?',
            (password_hash, session['user_id'])
        )
        db.commit()
        
        flash('Heslo bolo úspešne zmenené!', 'success')
    except Exception as e:
        db.rollback()
        flash('Nastala chyba pri zmene hesla.', 'danger')
        print(f"Change password error: {e}")
    finally:
        db.close()
    
    return redirect(url_for('settings'))

@app.route('/settings/delete-account', methods=['GET'])
@login_required
def delete_account():
    """Delete user account (placeholder)"""
    flash('Táto funkcia zatiaľ nie je implementovaná.', 'warning')
    return redirect(url_for('settings'))

# ===================================
# TASK CHECKLIST ROUTES
# ===================================

@app.route('/projects/<int:project_id>/tasks/<int:task_id>/checklist', methods=['GET'])
@login_required
def get_task_checklist(project_id, task_id):
    """Get checklist items for a task"""
    conn = get_db()
    cursor = conn.cursor()
    
    # Verify project access
    project = cursor.execute('''
        SELECT * FROM projects 
        WHERE id = ? AND (owner_id = ? OR id IN (
            SELECT project_id FROM project_members WHERE user_id = ?
        ))
    ''', (project_id, session['user_id'], session['user_id'])).fetchone()
    
    if not project:
        return jsonify({'error': 'Project not found'}), 404
    
    # Get checklist items
    items = cursor.execute('''
        SELECT id, content, is_completed, position
        FROM task_checklist_items
        WHERE task_id = ?
        ORDER BY position ASC, id ASC
    ''', (task_id,)).fetchall()
    
    return jsonify({
        'items': [dict(item) for item in items]
    })

@app.route('/projects/<int:project_id>/tasks/<int:task_id>/checklist', methods=['POST'])
@login_required
def save_task_checklist(project_id, task_id):
    """Save checklist items for a task (called during task edit)"""
    conn = get_db()
    cursor = conn.cursor()
    
    # Verify project access and contributor role
    project_member = cursor.execute('''
        SELECT role FROM project_members 
        WHERE project_id = ? AND user_id = ?
    ''', (project_id, session['user_id'])).fetchone()
    
    project_owner = cursor.execute('''
        SELECT id FROM projects WHERE id = ? AND owner_id = ?
    ''', (project_id, session['user_id'])).fetchone()
    
    is_contributor = project_member and project_member['role'] in ['manager', 'contributor']
    is_owner = project_owner is not None
    
    if not (is_contributor or is_owner):
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    try:
        checklist_data = request.form.get('checklist_data', '[]')
        items = json.loads(checklist_data)
        
        # Delete items marked for deletion
        for item in items:
            if item.get('is_deleted') and not str(item['id']).startswith('temp_'):
                cursor.execute('DELETE FROM task_checklist_items WHERE id = ? AND task_id = ?', 
                             (item['id'], task_id))
        
        # Update or insert items
        position = 0
        for item in items:
            if item.get('is_deleted'):
                continue
                
            if str(item['id']).startswith('temp_'):
                # New item
                cursor.execute('''
                    INSERT INTO task_checklist_items 
                    (task_id, content, is_completed, position, created_by)
                    VALUES (?, ?, ?, ?, ?)
                ''', (task_id, item['content'], 1 if item['is_completed'] else 0, 
                      position, session['user_id']))
            else:
                # Existing item
                cursor.execute('''
                    UPDATE task_checklist_items
                    SET content = ?, is_completed = ?, position = ?
                    WHERE id = ? AND task_id = ?
                ''', (item['content'], 1 if item['is_completed'] else 0, 
                      position, item['id'], task_id))
            
            position += 1
        
        conn.commit()
        return jsonify({'success': True})
    
    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/calendar')
@login_required
def calendar_view():
    """Calendar view of tasks"""
    db = get_db()
    
    # Get current date info
    now = datetime.now()
    try:
        year = int(request.args.get('year', now.year))
        month = int(request.args.get('month', now.month))
    except ValueError:
        year = now.year
        month = now.month
        
    # Calculate prev/next month
    if month == 1:
        prev_month = 12
        prev_year = year - 1
    else:
        prev_month = month - 1
        prev_year = year
        
    if month == 12:
        next_month = 1
        next_year = year + 1
    else:
        next_month = month + 1
        next_year = year
        
    # Get filters
    project_id = request.args.get('project_id')
    status = request.args.get('status')
    assignee_id = request.args.get('assignee_id')
    
    # Build query
    query = '''
        SELECT t.*, p.name as project_name
        FROM tasks t
        JOIN projects p ON t.project_id = p.id
        LEFT JOIN project_members pm ON p.id = pm.project_id
        WHERE (p.owner_id = ? OR pm.user_id = ?)
        AND t.due_date IS NOT NULL
        AND strftime('%Y-%m', t.due_date) = ?
    '''
    params = [session['user_id'], session['user_id'], f'{year:04d}-{month:02d}']
    
    if project_id:
        query += ' AND t.project_id = ?'
        params.append(project_id)
        
    if status:
        query += ' AND t.status = ?'
        params.append(status)
        
    if assignee_id:
        query += ' AND t.assignee_id = ?'
        params.append(assignee_id)
        
    query += ' ORDER BY t.due_date'
    
    tasks = db.execute(query, params).fetchall()
    
    # Organize tasks by day
    tasks_by_date = {}
    for task in tasks:
        # Assuming due_date is 'YYYY-MM-DD' or 'YYYY-MM-DD HH:MM:SS'
        day = int(task['due_date'][8:10])
        if day not in tasks_by_date:
            tasks_by_date[day] = []
        tasks_by_date[day].append(task)
        
    # Get projects for filter
    projects = db.execute('''
        SELECT DISTINCT p.id, p.name
        FROM projects p
        LEFT JOIN project_members pm ON p.id = pm.project_id
        WHERE p.owner_id = ? OR pm.user_id = ?
        ORDER BY p.name
    ''', (session['user_id'], session['user_id'])).fetchall()
    
    # Get users for filter (all users involved in user's projects)
    users = db.execute('''
        SELECT DISTINCT u.id, u.full_name
        FROM users u
        JOIN project_members pm ON u.id = pm.user_id
        JOIN projects p ON pm.project_id = p.id
        LEFT JOIN project_members pm2 ON p.id = pm2.project_id
        WHERE p.owner_id = ? OR pm2.user_id = ?
        ORDER BY u.full_name
    ''', (session['user_id'], session['user_id'])).fetchall()
    
    db.close()
    
    # Generate calendar matrix
    cal = calendar.monthcalendar(year, month)
    
    month_names = {
        1: 'Január', 2: 'Február', 3: 'Marec', 4: 'Apríl',
        5: 'Máj', 6: 'Jún', 7: 'Júl', 8: 'August',
        9: 'September', 10: 'Október', 11: 'November', 12: 'December'
    }
    
    return render_template('calendar.html',
                         calendar_matrix=cal,
                         tasks_by_date=tasks_by_date,
                         current_year=year,
                         current_month=month,
                         month_name=month_names[month],
                         prev_year=prev_year,
                         prev_month=prev_month,
                         next_year=next_year,
                         next_month=next_month,
                         projects=projects,
                         users=users,
                         filters={
                             'project_id': project_id,
                             'status': status,
                             'assignee_id': assignee_id
                         },
                         current_day=now.day,
                         is_current_month=(year == now.year and month == now.month))

# CLI command to initialize database
@app.cli.command('init-db')
def init_db_command():
    """Clear existing data and create new tables."""
    init_db()
    print('Database initialized.')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
