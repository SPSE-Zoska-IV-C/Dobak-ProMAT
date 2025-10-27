-- Migration: Add Task Checklist Feature
-- Date: 2025-10-26

-- Task checklist items table
CREATE TABLE IF NOT EXISTS task_checklist_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER NOT NULL,
    content TEXT NOT NULL,
    is_completed INTEGER DEFAULT 0 CHECK(is_completed IN (0, 1)),
    position INTEGER DEFAULT 0,
    created_by INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE CASCADE
);

-- Index for faster queries
CREATE INDEX IF NOT EXISTS idx_checklist_task ON task_checklist_items(task_id);
CREATE INDEX IF NOT EXISTS idx_checklist_position ON task_checklist_items(task_id, position);

-- Trigger to update updated_at timestamp
CREATE TRIGGER IF NOT EXISTS update_checklist_timestamp 
AFTER UPDATE ON task_checklist_items
BEGIN
    UPDATE task_checklist_items SET updated_at = CURRENT_TIMESTAMP 
    WHERE id = NEW.id;
END;
