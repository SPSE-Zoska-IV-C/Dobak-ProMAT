# Task Management (Úlohy) - Feature Documentation

## 🎯 Overview

Complete task management system integrated into projects with Kanban board visualization, full CRUD operations, and team collaboration features.

## ✅ Implemented Features

### 1. **Task Creation**
- **Route**: `POST /projects/<project_id>/tasks/create`
- **Access**: Project owners, managers, and contributors
- **Features**:
  - Title (required, min 3 characters)
  - Description (optional, multiline)
  - Priority levels: Low, Medium, High, Urgent
  - Assignment to team members
  - Due date setting
  - Automatic status initialization as "todo"

### 2. **Task Editing**
- **Route**: `POST /projects/<project_id>/tasks/<task_id>/edit`
- **Access**: Project owners, managers, and contributors
- **Features**:
  - Update all task fields
  - Change task status (todo → in_progress → review → done)
  - Reassign tasks
  - Modify priority and due dates
  - Access control validation

### 3. **Task Status Updates**
- **Route**: `POST /projects/<project_id>/tasks/<task_id>/status`
- **Features**:
  - Quick status changes
  - Prepared for drag-and-drop (future enhancement)
  - API endpoint for async updates
  - Status validation

### 4. **Task Deletion**
- **Route**: `POST /projects/<project_id>/tasks/<task_id>/delete`
- **Access**: Project owners and managers only
- **Features**:
  - Confirmation dialog
  - Permanent deletion
  - Access control

### 5. **Kanban Board Visualization**
- Four columns: Todo, In Progress, Review, Done
- Color-coded priority badges
- Task cards with:
  - Title and description preview
  - Priority indicator
  - Assignee information
  - Due date display
  - Edit button (for authorized users)

## 🎨 User Interface

### Task Card Features
- **Compact Design**: Shows essential info at a glance
- **Priority Badges**: Visual priority indication
  - Low: Blue
  - Medium: Yellow
  - High: Orange
  - Urgent: Red
- **Status Organization**: Auto-organized in Kanban columns
- **Interactive**: Click edit icon to modify
- **Responsive**: Adapts to mobile devices

### Create Task Modal
- Clean, focused form
- All fields in one place
- Member dropdown (owner + all project members)
- Date picker for due dates
- Priority selection
- Real-time form validation

### Edit Task Modal
- Pre-populated with current values
- Status dropdown for easy changes
- Delete button for quick removal
- Same fields as creation
- Cancel to abandon changes

## 📋 Usage Instructions

### Creating a Task

1. **Navigate** to a project you own or are a contributor to
2. **Click** "➕ Nová Úloha" button in the Tasks tab
3. **Fill in**:
   - Task title (required)
   - Description (optional)
   - Select priority
   - Assign to team member
   - Set due date (optional)
4. **Click** "Vytvoriť Úlohu"
5. Task appears in "Todo" column

### Editing a Task

1. **Click** the edit icon (✎) on any task card
2. **Modify** fields as needed:
   - Change title or description
   - Update status to move between columns
   - Change priority
   - Reassign to different member
   - Update due date
3. **Click** "Uložiť Zmeny" to save
4. Or click "Vymazať" to delete task

### Deleting a Task

**Method 1**: From Edit Modal
1. Click edit icon on task
2. Click "Vymazať" button
3. Confirm deletion

**Method 2**: Direct deletion (managers/owners only)
- Access through edit modal only for safety

## 🔐 Permissions

| Role | Create | Edit | Delete | View |
|------|--------|------|--------|------|
| **Owner** | ✅ | ✅ | ✅ | ✅ |
| **Manager** | ✅ | ✅ | ✅ | ✅ |
| **Contributor** | ✅ | ✅ | ❌ | ✅ |
| **Reader** | ❌ | ❌ | ❌ | ✅ |

## 🎯 Task Workflow

```
┌──────┐    ┌─────────────┐    ┌────────┐    ┌──────┐
│ TODO │ -> │ IN PROGRESS │ -> │ REVIEW │ -> │ DONE │
└──────┘    └─────────────┘    └────────┘    └──────┘
```

### Status Meanings

- **Todo**: Not started, backlog
- **In Progress**: Actively being worked on
- **Review**: Completed, awaiting review
- **Done**: Fully completed and approved

## 💡 Best Practices

1. **Clear Titles**: Use descriptive, action-oriented titles
2. **Detailed Descriptions**: Add context and requirements
3. **Appropriate Priority**: 
   - Urgent: Critical, blocks other work
   - High: Important, should be done soon
   - Medium: Standard priority
   - Low: Nice to have, can wait
4. **Assignment**: Assign to someone before moving to "In Progress"
5. **Due Dates**: Set realistic deadlines
6. **Status Updates**: Keep status current for team visibility

## 🔄 Integration Points

- **Dashboard**: Recent tasks show on user dashboard
- **Project Detail**: Full Kanban board in project view
- **Member Management**: Assignee dropdown pulls from project members
- **Audit Logs**: (Future) Task changes logged for history

## 📊 Sample Data

The seeded database includes 10 sample tasks across 3 projects:

**Webová Aplikácia Project**:
- 2 completed tasks (database schema, authentication)
- 1 in progress (Dashboard UI)
- 2 todo (document upload, RAG integration)

**Mobilná App Project**:
- 1 in progress (UI prototype)
- 2 todo (API integration, push notifications)

**Dokumentácia Project**:
- 1 in progress (user manual)
- 1 todo (API documentation)

## 🎨 Visual Indicators

### Priority Colors
- 🔵 **Low**: Light blue badge
- 🟡 **Medium**: Yellow/amber badge
- 🟠 **High**: Orange badge
- 🔴 **Urgent**: Red badge

### Status Indicators
- **Todo**: Default card style
- **In Progress**: Cyan accent
- **Review**: Amber accent
- **Done**: Muted, success green accent

## 🚀 Future Enhancements

- [ ] Drag-and-drop between columns
- [ ] Task comments and discussion
- [ ] File attachments to tasks
- [ ] Task search and filtering
- [ ] Bulk operations
- [ ] Task templates
- [ ] Time tracking
- [ ] Subtasks/checklists
- [ ] Email notifications on assignment
- [ ] Task dependencies

## 🐛 Known Limitations

- No drag-and-drop yet (use edit modal to change status)
- No task comments system
- No file attachments
- No task history/activity log
- No bulk status updates

## 📝 Database Schema

### Tasks Table Fields
- `id`: Unique identifier
- `project_id`: Parent project
- `title`: Task name
- `description`: Detailed description
- `status`: todo, in_progress, review, done
- `priority`: low, medium, high, urgent
- `assignee_id`: User assigned to task
- `created_by`: User who created task
- `due_date`: Deadline
- `created_at`: Creation timestamp
- `updated_at`: Last update timestamp (auto-updated by trigger)

## 🎓 Test Scenarios

### Scenario 1: Create First Task
1. Login as `admin` / `admin123`
2. Open "Webová Aplikácia" project
3. Create a new task with high priority
4. Assign to jnovak
5. Set due date for next week

### Scenario 2: Move Task Through Workflow
1. Find a "todo" task
2. Edit and change status to "in_progress"
3. Later edit and move to "review"
4. Finally mark as "done"

### Scenario 3: Team Collaboration
1. Login as project manager
2. Create task assigned to contributor
3. Logout, login as contributor
4. View assigned task on dashboard
5. Update task progress

---

**Status**: ✅ Fully Implemented and Tested
**Version**: 1.0.0
**Last Updated**: October 20, 2025
