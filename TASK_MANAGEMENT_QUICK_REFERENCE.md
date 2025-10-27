# Quick Reference: New Task Management Endpoints

## API Endpoints

### List Tasks with Filters
```http
GET /projects/{project_id}/tasks?status={status}&assignee_id={id}&priority={priority}&search={query}
```
**Example:**
```bash
curl http://localhost:5001/projects/1/tasks?status=todo&priority=high
```

### Reorder Task
```http
POST /projects/{project_id}/tasks/{task_id}/reorder
```
**Parameters:**
- `position` (required) - New position integer
- `status` (optional) - New status if changing columns

**Example:**
```bash
curl -X POST http://localhost:5001/projects/1/tasks/5/reorder \
  -d "position=2&status=in_progress"
```

### Get Task Comments
```http
GET /projects/{project_id}/tasks/{task_id}/comments
```
**Response:**
```json
{
  "comments": [
    {
      "id": 1,
      "content": "Comment text",
      "user_id": 2,
      "full_name": "John Doe",
      "username": "johndoe",
      "created_at": "2025-10-26 14:30:00"
    }
  ]
}
```

### Add Task Comment
```http
POST /projects/{project_id}/tasks/{task_id}/comments
```
**Parameters:**
- `content` (required) - Comment text

**Example:**
```bash
curl -X POST http://localhost:5001/projects/1/tasks/5/comments \
  -d "content=Great work!"
```

### Delete Comment
```http
POST /projects/{project_id}/tasks/{task_id}/comments/{comment_id}/delete
```

### Search Tasks
```http
GET /projects/{project_id}/tasks/search?q={query}
```
**Example:**
```bash
curl http://localhost:5001/projects/1/tasks/search?q=bug+fix
```

## JavaScript Functions (Frontend)

### Show Task Detail Modal
```javascript
showTaskDetail(taskCard)
```
Opens the task detail modal with comments for the clicked task card.

### Load Comments
```javascript
loadComments(taskId)
```
Fetches and displays comments for a specific task via AJAX.

### Add Comment
```javascript
addComment(event)
```
Submits a new comment via AJAX without page reload.

### Edit from Detail
```javascript
editTaskFromDetail()
```
Opens the edit modal for the currently viewed task.

## Database Schema

### task_comments Table
```sql
CREATE TABLE task_comments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

### tasks Table (Updated)
Added `position INTEGER DEFAULT 0` for kanban ordering.

## Usage Examples

### Filter Tasks by Status
Visit: `/projects/1/tasks?status=in_progress`

### Search Tasks
Visit: `/projects/1/tasks/search?q=urgent+bug`

### Click Task Card
Click any task card in the kanban view to open the detail modal with comments.

### Add Comment
1. Open task detail modal
2. Type comment in textarea
3. Click "Pridať Komentár"
4. Comment appears instantly (AJAX)

### Reorder Tasks (API)
Used internally by kanban drag & drop (future implementation).

## Slovak Translations

| English | Slovak |
|---------|--------|
| Comments | Komentáre |
| Add Comment | Pridať Komentár |
| Delete | Vymazať |
| Edit | Upraviť |
| Close | Zavrieť |
| Write a comment... | Napíšte komentár... |
| No comments yet. | Zatiaľ žiadne komentáre. |
| Task Detail | Detail úlohy |
| Status | Stav |
| Priority | Priorita |
| Assigned to | Priradené |
| Due date | Termín |
| Description | Popis |
