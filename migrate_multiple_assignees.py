"""
Migration script to add support for multiple assignees per task
Run with: python3 migrate_multiple_assignees.py
"""
import sqlite3
from datetime import datetime

DB_FILE = 'project_management.db'

def migrate():
    """Migrate database to support multiple assignees"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    print("🔄 Starting migration: Multiple assignees for tasks...")
    
    try:
        # Create new task_assignees table
        print("📋 Creating task_assignees table...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS task_assignees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                UNIQUE(task_id, user_id)
            )
        ''')
        
        # Create index for performance
        print("📊 Creating indexes...")
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_task_assignees_task 
            ON task_assignees(task_id)
        ''')
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_task_assignees_user 
            ON task_assignees(user_id)
        ''')
        
        # Migrate existing assignee_id data to task_assignees table
        print("🔀 Migrating existing assignees...")
        cursor.execute('''
            INSERT OR IGNORE INTO task_assignees (task_id, user_id, assigned_at)
            SELECT id, assignee_id, created_at
            FROM tasks
            WHERE assignee_id IS NOT NULL
        ''')
        
        rows_migrated = cursor.rowcount
        print(f"   ✓ Migrated {rows_migrated} existing assignees")
        
        # Note: We'll keep the assignee_id column for backward compatibility
        # but it will no longer be the primary source of truth
        
        conn.commit()
        print("✅ Migration completed successfully!")
        
    except Exception as e:
        conn.rollback()
        print(f"❌ Migration failed: {e}")
        raise
    finally:
        conn.close()

if __name__ == '__main__':
    migrate()
