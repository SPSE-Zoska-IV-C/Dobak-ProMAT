"""
Seed script to populate the database with sample data
Run with: python seed_data.py
"""
import sqlite3
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash

DB_FILE = 'project_management.db'
HASH_METHOD = 'pbkdf2:sha256'  # Python 3.9 compatible

def seed_database():
    """Add sample data to the database"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    print("🌱 Seeding database with sample data...")
    
    # Check if data already exists
    cursor.execute('SELECT COUNT(*) FROM users WHERE username = "admin"')
    admin_exists = cursor.fetchone()[0] > 0
    
    if admin_exists:
        print(f"ℹ️  Sample admin user already exists. Skipping seed.")
        conn.close()
        return
    
    # Create sample users
    users = [
        ('admin', 'admin@example.com', 'Admin User', generate_password_hash('admin123', method=HASH_METHOD), 'admin'),
        ('jnovak', 'jan.novak@example.com', 'Ján Novák', generate_password_hash('password123', method=HASH_METHOD), 'manager'),
        ('mkovac', 'maria.kovac@example.com', 'Mária Kováčová', generate_password_hash('password123', method=HASH_METHOD), 'member'),
        ('phorvath', 'peter.horvath@example.com', 'Peter Horváth', generate_password_hash('password123', method=HASH_METHOD), 'member'),
    ]
    
    print("👥 Creating users...")
    cursor.executemany(
        'INSERT INTO users (username, email, full_name, password_hash, role, created_at) VALUES (?, ?, ?, ?, ?, ?)',
        [(u[0], u[1], u[2], u[3], u[4], datetime.now()) for u in users]
    )
    conn.commit()
    
    # Get user IDs
    cursor.execute('SELECT id, username FROM users')
    user_map = {username: user_id for user_id, username in cursor.fetchall()}
    
    # Create sample projects
    projects = [
        ('Webová Aplikácia', 'Vývoj novej webovej aplikácie pre projektový manažment', user_map['admin'], 'active'),
        ('Mobilná App', 'Mobilná verzia aplikácie pre iOS a Android', user_map['jnovak'], 'active'),
        ('Dokumentácia', 'Technická a používateľská dokumentácia', user_map['jnovak'], 'active'),
    ]
    
    print("📁 Creating projects...")
    cursor.executemany(
        'INSERT INTO projects (name, description, owner_id, status, created_at) VALUES (?, ?, ?, ?, ?)',
        [(p[0], p[1], p[2], p[3], datetime.now() - timedelta(days=30)) for p in projects]
    )
    conn.commit()
    
    # Get project IDs
    cursor.execute('SELECT id, name FROM projects')
    project_map = {name: proj_id for proj_id, name in cursor.fetchall()}
    
    # Add project members
    print("👥 Adding project members...")
    members = [
        (project_map['Webová Aplikácia'], user_map['jnovak'], 'manager'),
        (project_map['Webová Aplikácia'], user_map['mkovac'], 'contributor'),
        (project_map['Mobilná App'], user_map['mkovac'], 'contributor'),
        (project_map['Mobilná App'], user_map['phorvath'], 'reader'),
        (project_map['Dokumentácia'], user_map['phorvath'], 'contributor'),
    ]
    
    cursor.executemany(
        'INSERT INTO project_members (project_id, user_id, role, joined_at) VALUES (?, ?, ?, ?)',
        [(m[0], m[1], m[2], datetime.now() - timedelta(days=20)) for m in members]
    )
    conn.commit()
    
    # Create sample tasks
    print("✓ Creating tasks...")
    tasks = [
        # Webová Aplikácia tasks
        (project_map['Webová Aplikácia'], 'Návrh databázovej schémy', 'Vytvoriť ER diagram a SQL schému', 'done', 'high', user_map['jnovak'], user_map['admin']),
        (project_map['Webová Aplikácia'], 'Implementácia autentifikácie', 'Registrácia, prihlásenie, session management', 'done', 'high', user_map['jnovak'], user_map['admin']),
        (project_map['Webová Aplikácia'], 'Dashboard UI', 'Responzívny dashboard s prehľadom projektov', 'in_progress', 'medium', user_map['mkovac'], user_map['admin']),
        (project_map['Webová Aplikácia'], 'Upload dokumentov', 'Podpora PDF a DOCX súborov', 'todo', 'high', user_map['jnovak'], user_map['admin']),
        (project_map['Webová Aplikácia'], 'RAG integrácia', 'Implementovať AI chat nad dokumentmi', 'todo', 'medium', user_map['jnovak'], user_map['admin']),
        
        # Mobilná App tasks
        (project_map['Mobilná App'], 'Prototyp UI', 'Wireframes a mockupy', 'in_progress', 'high', user_map['mkovac'], user_map['jnovak']),
        (project_map['Mobilná App'], 'API integrácia', 'Pripojenie na backend API', 'todo', 'high', user_map['phorvath'], user_map['jnovak']),
        (project_map['Mobilná App'], 'Push notifikácie', 'Implementácia push notifications', 'todo', 'low', None, user_map['jnovak']),
        
        # Dokumentácia tasks
        (project_map['Dokumentácia'], 'Používateľská príručka', 'Manuál pre koncových používateľov', 'in_progress', 'medium', user_map['phorvath'], user_map['jnovak']),
        (project_map['Dokumentácia'], 'API dokumentácia', 'OpenAPI/Swagger špecifikácia', 'todo', 'medium', user_map['phorvath'], user_map['jnovak']),
    ]
    
    cursor.executemany(
        '''INSERT INTO tasks (project_id, title, description, status, priority, assignee_id, created_by, created_at, due_date)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
        [(t[0], t[1], t[2], t[3], t[4], t[5], t[6], datetime.now() - timedelta(days=15), datetime.now() + timedelta(days=10)) for t in tasks]
    )
    conn.commit()
    
    # Add some audit logs
    print("📝 Creating audit logs...")
    cursor.execute(
        'INSERT INTO audit_logs (user_id, action, entity_type, entity_id, details, created_at) VALUES (?, ?, ?, ?, ?, ?)',
        (user_map['admin'], 'seed', 'database', 0, 'Database seeded with sample data', datetime.now())
    )
    conn.commit()
    
    conn.close()
    
    print("✅ Database seeding completed!")
    print("\n📊 Sample accounts created:")
    print("   Admin:  username='admin', password='admin123'")
    print("   User 1: username='jnovak', password='password123'")
    print("   User 2: username='mkovac', password='password123'")
    print("   User 3: username='phorvath', password='password123'")
    print("\n🚀 You can now login with any of these accounts!")

if __name__ == '__main__':
    seed_database()
