# ProjektMaster - Project Management Features

## 🎉 Implemented Features

### Project Creation & Management

✅ **Create New Projects**
- Navigate to Dashboard → Click "Nový Projekt"
- Enter project name (min 3 characters) and description
- Projects are automatically set to "active" status
- Owner is automatically assigned as the project creator

✅ **View Project Details**
- Click "Otvoriť" on any project from the dashboard
- Tabbed interface with:
  - **Tasks Tab** - Kanban board view (Todo, In Progress, Review, Done)
  - **Documents Tab** - List of uploaded documents (coming soon)
  - **Members Tab** - Project team members with roles

✅ **Edit Projects**
- Only project owners can edit project details
- Update project name, description, and status
- Status options: Active, Completed, Archived
- Changes are logged in audit trail

✅ **Project Member Management**
- Add team members to projects
- Assign roles: Reader, Contributor, or Manager
- Remove members from projects
- View all project members with their roles

✅ **Delete Projects**
- Project owners can permanently delete projects
- Confirmation dialog to prevent accidental deletion
- Cascade deletion removes all related tasks, documents, etc.
- Deletion is logged in audit trail

### User Roles & Permissions

**Owner**
- Full control over the project
- Can add/remove members
- Can edit project details
- Can delete the project

**Manager** (via project_members)
- Can manage tasks and documents
- Cannot edit project settings
- Cannot add/remove members

**Contributor**
- Can create and edit tasks
- Can upload documents
- Read access to all project data

**Reader**
- Read-only access
- Can view all project information
- Cannot make changes

### Dashboard Features

✅ **Statistics Cards**
- Total projects count
- Total tasks assigned to user
- Pending tasks (todo + in_progress)
- Total documents across all projects

✅ **Projects Overview**
- Grid view of all user's projects
- Shows project status badge
- Displays task and document counts
- Quick access to project details

✅ **Recent Tasks**
- List of latest tasks assigned to the user
- Shows task status and priority
- Displays associated project name

## 🚀 Quick Start

### Login with Sample Accounts

The database has been seeded with sample data:

1. **Admin Account**
   - Username: `admin`
   - Password: `admin123`
   - Role: Administrator
   - Has access to 1 project with sample tasks

2. **Manager Account**
   - Username: `jnovak`
   - Password: `password123'
   - Role: Manager
   - Owns 2 projects, member of 1 project

3. **Member Accounts**
   - Username: `mkovac` / Password: `password123`
   - Username: `phorvath` / Password: `password123`
   - Both are members of various projects

### Testing Workflows

#### Create a Project
1. Login as any user
2. Go to Dashboard
3. Click "➕ Nový Projekt"
4. Fill in name and description
5. Click "Vytvoriť Projekt"

#### Manage Project Members
1. Open a project you own
2. Click "Members" tab
3. Click "➕ Pridať Člena"
4. Select user and assign role
5. Click "Pridať"

#### Edit Project
1. Open a project you own
2. Click "✎ Upraviť"
3. Modify details
4. Click "Uložiť Zmeny"

#### Delete Project
1. Open a project you own
2. Click "🗑 Vymazať"
3. Confirm deletion

## 📊 Database Schema

### Tables Used

- **projects** - Project information
- **project_members** - Project team members with roles
- **tasks** - Project tasks (displayed in Kanban board)
- **users** - User accounts
- **audit_logs** - Activity logging

## 🔜 Coming Next

- [ ] Task CRUD operations
- [ ] Document upload (PDF/DOCX)
- [ ] RAG/AI chat over documents
- [ ] Real-time notifications
- [ ] Advanced search and filtering

## 🐛 Known Issues

- Datetime deprecation warnings (Python 3.12+) - cosmetic only
- Document upload UI exists but functionality not yet implemented
- Task creation button shows placeholder alert

## 💡 Tips

1. **Access Control**: Only project owners can edit settings and manage members
2. **Audit Trail**: All project creations, updates, and deletions are logged
3. **Cascade Delete**: Deleting a project removes all related data
4. **Member Roles**: Choose appropriate roles - Readers can only view, Contributors can edit content, Managers have full access except settings

## 📸 Screenshots

### Dashboard
- Clean overview of all projects
- Statistics at a glance
- Quick access to recent tasks

### Project Detail
- Tabbed interface for organization
- Kanban board for task visualization
- Easy member management

### Project Creation
- Simple, focused form
- Validation to ensure data quality
- Immediate feedback

---

**Built with:** Python Flask, SQLite, Modern CSS
**Version:** 1.0.0 (MVP)
**Last Updated:** October 20, 2025
