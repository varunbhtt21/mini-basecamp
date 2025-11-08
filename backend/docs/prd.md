# Mini Basecamp - Simplified MVP Documentation

## 📋 Project Overview

A streamlined project management platform focusing on core collaboration features. This MVP removes complexity while maintaining professional architecture and room for future expansion.

---

## 🎯 MVP Scope Definition

### ✅ Included Features (Phase 1)
1. **Projects Module** - Create and manage projects
2. **Project Members** - Add/remove team members
3. **Project Dashboard** - Overview of project activity
4. **Message Board** - Announcements and discussions
5. **To-Dos** - Task management
6. **Docs** - Document creation and editing
7. **Files** - File upload and management
8. **Chat** - Real-time team communication

### ❌ Excluded (Future Phases)
- User roles/permissions (everyone is equal member for now)
- Calendar/Schedule
- Email notifications
- Search functionality
- Dark mode
- Activity logs
- Complex notification system
- Guest/Client access

---

## 🏗️ Simplified Architecture

```
┌─────────────────────────────────────────────────────┐
│               MINI BASECAMP MVP                      │
├─────────────────────────────────────────────────────┤
│                                                       │
│  ┌──────────────┐         ┌──────────────┐          │
│  │   Projects   │────────▶│    Users     │          │
│  │    Module    │         │ (Auth Only)  │          │
│  └──────────────┘         └──────────────┘          │
│         │                                             │
│         │ Each Project Contains:                     │
│         │                                             │
│  ┌──────▼──────────────────────────────────────┐    │
│  │     PROJECT CONTAINER                       │    │
│  ├─────────────────────────────────────────────┤    │
│  │                                              │    │
│  │  ┌─────────────┐  ┌─────────────┐          │    │
│  │  │  Dashboard  │  │  Messages   │          │    │
│  │  └─────────────┘  └─────────────┘          │    │
│  │                                              │    │
│  │  ┌─────────────┐  ┌─────────────┐          │    │
│  │  │   To-Dos    │  │    Docs     │          │    │
│  │  └─────────────┘  └─────────────┘          │    │
│  │                                              │    │
│  │  ┌─────────────┐  ┌─────────────┐          │    │
│  │  │    Files    │  │    Chat     │          │    │
│  │  └─────────────┘  └─────────────┘          │    │
│  │                                              │    │
│  └──────────────────────────────────────────────┘    │
│                                                       │
└─────────────────────────────────────────────────────┘
```

---

## 📊 Feature Specifications

### 1. **Projects Module**

#### User Stories
- As a user, I can create a new project
- As a user, I can view all my projects
- As a user, I can see projects where I'm a member
- As a user, I can edit project details (name, description)
- As a user, I can delete projects I created

#### Data Model
```python
Project {
    id: ObjectId
    name: String (required, max 100 chars)
    description: String (optional, max 500 chars)
    creator_id: ObjectId (ref: User)
    created_at: DateTime
    updated_at: DateTime
    status: Enum["active", "archived"]
    color: String (hex code for UI theming)
}
```

#### API Endpoints
```
POST   /api/projects                    - Create project
GET    /api/projects                    - List user's projects
GET    /api/projects/{id}               - Get project details
PATCH  /api/projects/{id}               - Update project
DELETE /api/projects/{id}               - Delete project
POST   /api/projects/{id}/archive       - Archive project
```

#### Business Rules
- Project name is required and must be unique per user
- Only creator can delete project
- All members can edit project details
- Deleting project deletes all associated data (messages, todos, etc.)
- Archiving hides project from active list but preserves data

#### UI Components
**Project List Page:**
```
┌─────────────────────────────────────────────────────┐
│  My Projects                        [+ New Project] │
├─────────────────────────────────────────────────────┤
│                                                      │
│  ┌──────────────────────────────────────┐          │
│  │ 🔵 Website Redesign                  │          │
│  │ Team collaboration on new site       │          │
│  │ 3 members • Updated 2 hours ago      │          │
│  └──────────────────────────────────────┘          │
│                                                      │
│  ┌──────────────────────────────────────┐          │
│  │ 🟢 Marketing Campaign                │          │
│  │ Q4 product launch                    │          │
│  │ 5 members • Updated yesterday        │          │
│  └──────────────────────────────────────┘          │
│                                                      │
└─────────────────────────────────────────────────────┘
```

**Create Project Modal:**
```
┌─────────────────────────────────────┐
│  Create New Project                 │
├─────────────────────────────────────┤
│                                      │
│  Project Name *                     │
│  [________________________]         │
│                                      │
│  Description                        │
│  [________________________]         │
│  [________________________]         │
│  [________________________]         │
│                                      │
│  Color Theme                        │
│  ⚫ 🔵 🟢 🟡 🔴 🟣              │
│                                      │
│         [Cancel]  [Create Project]  │
└─────────────────────────────────────┘
```

---

### 2. **Project Members**

#### User Stories
- As a user, I can add members to my project
- As a user, I can view all project members
- As a user, I can remove members from project
- As a user, I receive notification when added to project

#### Data Model
```python
ProjectMember {
    id: ObjectId
    project_id: ObjectId (ref: Project)
    user_id: ObjectId (ref: User)
    added_by: ObjectId (ref: User)
    joined_at: DateTime
}

User {
    id: ObjectId
    email: String (unique, required)
    password_hash: String (required)
    full_name: String (required)
    avatar_url: String (optional)
    created_at: DateTime
}
```

#### API Endpoints
```
GET    /api/projects/{id}/members           - List project members
POST   /api/projects/{id}/members           - Add member
DELETE /api/projects/{id}/members/{user_id} - Remove member
```

#### Business Rules
- Any project member can add new members
- Any member can remove other members (simplified for MVP)
- Creator cannot be removed from project
- User must exist in system to be added (search by email)
- Removing member doesn't delete their contributions (messages, todos remain)

#### UI Components
**Members Panel (Sidebar):**
```
┌─────────────────────────────────┐
│  Team Members (5)    [+ Add]    │
├─────────────────────────────────┤
│  👤 Varun Bhatt (You)           │
│     Creator                      │
│                                  │
│  👤 Riya Sharma        [Remove] │
│     Joined 2 days ago           │
│                                  │
│  👤 John Doe           [Remove] │
│     Joined 1 week ago           │
│                                  │
└─────────────────────────────────┘
```

**Add Member Modal:**
```
┌─────────────────────────────────┐
│  Add Team Member                │
├─────────────────────────────────┤
│                                  │
│  Email Address                  │
│  [riya@example.com____]  [Add]  │
│                                  │
│  Current Members:               │
│  • varun@example.com            │
│  • john@example.com             │
│                                  │
│              [Done]              │
└─────────────────────────────────┘
```

---

### 3. **Project Dashboard**

#### User Stories
- As a user, I see an overview when I open a project
- As a user, I can quickly navigate to different sections
- As a user, I see recent activity at a glance

#### Dashboard Widgets

**1. Quick Stats:**
```
┌─────────────────────────────────────────────────────┐
│  Website Redesign                    5 members      │
├─────────────────────────────────────────────────────┤
│                                                      │
│  ┌───────┐  ┌───────┐  ┌───────┐  ┌───────┐       │
│  │  12   │  │   8   │  │  23   │  │  15   │       │
│  │ Tasks │  │  Docs │  │ Files │  │ Chats │       │
│  └───────┘  └───────┘  └───────┘  └───────┘       │
│                                                      │
└─────────────────────────────────────────────────────┘
```

**2. Recent Activity:**
```
┌─────────────────────────────────────────────────────┐
│  Recent Activity                                     │
├─────────────────────────────────────────────────────┤
│  • Riya uploaded design_mockup.png        2h ago    │
│  • Varun completed task "Create Header"   5h ago    │
│  • John posted "Sprint Planning"          1d ago    │
│  • Riya created doc "API Specs"           2d ago    │
└─────────────────────────────────────────────────────┘
```

**3. Quick Access:**
```
┌─────────────────────────────────────────────────────┐
│  Quick Actions                                       │
├─────────────────────────────────────────────────────┤
│  [📝 New Message] [✅ Add Task] [📄 New Doc]        │
│  [📁 Upload File] [💬 Open Chat]                    │
└─────────────────────────────────────────────────────┘
```

**4. Pending Tasks:**
```
┌─────────────────────────────────────────────────────┐
│  My Pending Tasks (3)              → View All       │
├─────────────────────────────────────────────────────┤
│  [ ] Create responsive layout                       │
│  [ ] Write API documentation                        │
│  [ ] Review design mockups                          │
└─────────────────────────────────────────────────────┘
```

#### Layout
```
┌──────────────────────────────────────────────────────┐
│  ← Back to Projects    Website Redesign    Settings │
├──────┬───────────────────────────────────────────────┤
│      │                                                │
│ Nav  │            DASHBOARD CONTENT                  │
│      │                                                │
│ 📊   │  [Quick Stats]        [Recent Activity]       │
│ Dash │                                                │
│      │  [Quick Actions]      [Pending Tasks]         │
│ 💬   │                                                │
│ Msgs │                                                │
│      │                                                │
│ ✅   │                                                │
│ Todo │                                                │
│      │                                                │
│ 📄   │                                                │
│ Docs │                                                │
│      │                                                │
│ 📁   │                                                │
│ File │                                                │
│      │                                                │
│ 💬   │                                                │
│ Chat │                                                │
│      │                                                │
│ 👥   │                                                │
│ Team │                                                │
└──────┴───────────────────────────────────────────────┘
```

---

### 4. **Message Board**

#### User Stories
- As a user, I can post a message with title and content
- As a user, I can view all messages in a project
- As a user, I can comment on messages
- As a user, I can edit/delete my own messages
- As a user, I can attach files to messages

#### Data Model
```python
Message {
    id: ObjectId
    project_id: ObjectId (ref: Project)
    author_id: ObjectId (ref: User)
    title: String (required, max 200 chars)
    body: Text (required, rich text HTML)
    created_at: DateTime
    updated_at: DateTime
    pinned: Boolean (default: false)
    comment_count: Integer (computed)
}

MessageComment {
    id: ObjectId
    message_id: ObjectId (ref: Message)
    author_id: ObjectId (ref: User)
    content: Text (required)
    created_at: DateTime
    updated_at: DateTime
}
```

#### API Endpoints
```
# Messages
GET    /api/projects/{id}/messages              - List messages
POST   /api/projects/{id}/messages              - Create message
GET    /api/projects/{id}/messages/{msg_id}     - Get message details
PATCH  /api/projects/{id}/messages/{msg_id}     - Update message
DELETE /api/projects/{id}/messages/{msg_id}     - Delete message
POST   /api/projects/{id}/messages/{msg_id}/pin - Pin/unpin message

# Comments
GET    /api/messages/{id}/comments              - List comments
POST   /api/messages/{id}/comments              - Add comment
PATCH  /api/comments/{id}                       - Update comment
DELETE /api/comments/{id}                       - Delete comment
```

#### Business Rules
- Title and body are required
- Only author can edit/delete own message
- Any member can pin/unpin messages
- Deleting message deletes all comments
- Support basic rich text (bold, italic, lists, links)
- Comments are flat (no threading for MVP)

#### UI Components
**Message List:**
```
┌─────────────────────────────────────────────────────┐
│  Message Board                    [+ New Message]   │
├─────────────────────────────────────────────────────┤
│                                                      │
│  📌 PINNED                                          │
│  ┌──────────────────────────────────────────────┐  │
│  │ 📌 Sprint Planning Meeting Notes             │  │
│  │ Summary from today's planning session...     │  │
│  │ By Varun • 3 comments • 2 days ago          │  │
│  └──────────────────────────────────────────────┘  │
│                                                      │
│  📝 RECENT MESSAGES                                 │
│  ┌──────────────────────────────────────────────┐  │
│  │ Design System Updates                        │  │
│  │ New components added to Figma library...     │  │
│  │ By Riya • 5 comments • 5 hours ago          │  │
│  └──────────────────────────────────────────────┘  │
│                                                      │
│  ┌──────────────────────────────────────────────┐  │
│  │ Client Feedback Summary                      │  │
│  │ Key points from client meeting yesterday...  │  │
│  │ By John • 2 comments • 1 day ago            │  │
│  └──────────────────────────────────────────────┘  │
│                                                      │
└─────────────────────────────────────────────────────┘
```

**Message Detail View:**
```
┌─────────────────────────────────────────────────────┐
│  ← Back to Messages                     [Edit] [📌] │
├─────────────────────────────────────────────────────┤
│                                                      │
│  Sprint Planning Meeting Notes                      │
│  By Varun Bhatt • Posted 2 days ago                │
│                                                      │
│  ─────────────────────────────────────────────      │
│                                                      │
│  Here's a summary of our sprint planning:           │
│                                                      │
│  • Sprint goal: Complete homepage redesign          │
│  • Tasks assigned to team members                   │
│  • Deadline: Next Friday                            │
│                                                      │
│  Next meeting: Monday 10 AM                         │
│                                                      │
│  ─────────────────────────────────────────────      │
│                                                      │
│  💬 Comments (3)                                    │
│                                                      │
│  👤 Riya Sharma                     2 days ago      │
│     Great summary! I'll start on the header today.  │
│                                                      │
│  👤 John Doe                        2 days ago      │
│     Can we schedule a design review this week?      │
│                                                      │
│  👤 Varun Bhatt                     1 day ago       │
│     @John Yes, let's do Thursday at 2 PM            │
│                                                      │
│  ─────────────────────────────────────────────      │
│  [Write a comment...___________________] [Post]     │
│                                                      │
└─────────────────────────────────────────────────────┘
```

**New Message Form:**
```
┌─────────────────────────────────────────────────────┐
│  New Message                                         │
├─────────────────────────────────────────────────────┤
│                                                      │
│  Title *                                            │
│  [_________________________________________]        │
│                                                      │
│  Message Content *                                  │
│  ┌─────────────────────────────────────────────┐   │
│  │ B  I  U  • List  1. Numbered  🔗 Link      │   │
│  ├─────────────────────────────────────────────┤   │
│  │                                              │   │
│  │ Write your message here...                  │   │
│  │                                              │   │
│  │                                              │   │
│  │                                              │   │
│  └─────────────────────────────────────────────┘   │
│                                                      │
│                      [Cancel]  [Post Message]       │
└─────────────────────────────────────────────────────┘
```

---

### 5. **To-Dos**

#### User Stories
- As a user, I can create task lists to organize work
- As a user, I can add tasks to lists
- As a user, I can assign tasks to team members
- As a user, I can mark tasks as complete
- As a user, I can see who's assigned to what

#### Data Model
```python
TodoList {
    id: ObjectId
    project_id: ObjectId (ref: Project)
    name: String (required, max 100 chars)
    description: String (optional)
    created_at: DateTime
    position: Integer (for ordering)
}

Todo {
    id: ObjectId
    list_id: ObjectId (ref: TodoList)
    project_id: ObjectId (ref: Project)
    title: String (required, max 200 chars)
    description: Text (optional)
    assigned_to: ObjectId[] (ref: User, can be multiple)
    due_date: DateTime (optional)
    completed: Boolean (default: false)
    completed_at: DateTime (optional)
    completed_by: ObjectId (ref: User, optional)
    position: Integer (for ordering)
    created_at: DateTime
}
```

#### API Endpoints
```
# Todo Lists
GET    /api/projects/{id}/todo-lists           - List all todo lists
POST   /api/projects/{id}/todo-lists           - Create todo list
PATCH  /api/todo-lists/{id}                    - Update todo list
DELETE /api/todo-lists/{id}                    - Delete todo list

# Todos
GET    /api/todo-lists/{id}/todos              - List todos in list
POST   /api/todo-lists/{id}/todos              - Create todo
PATCH  /api/todos/{id}                         - Update todo
DELETE /api/todos/{id}                         - Delete todo
POST   /api/todos/{id}/complete                - Toggle completion
PATCH  /api/todos/reorder                      - Reorder todos
```

#### Business Rules
- Task lists group related tasks
- Tasks can be assigned to multiple people
- Any member can create/complete tasks
- Completed tasks remain visible (with strikethrough)
- Tasks can be reordered via drag-and-drop
- Due dates are optional
- Overdue tasks highlighted in red

#### UI Components
**To-Do Lists View:**
```
┌─────────────────────────────────────────────────────┐
│  To-Dos                          [+ New List]       │
├─────────────────────────────────────────────────────┤
│                                                      │
│  Design Tasks ────────────────────── 3/5 Complete   │
│  ┌──────────────────────────────────────────────┐  │
│  │ ✅ Create wireframes        @Riya            │  │
│  │ ✅ Design header component  @Riya            │  │
│  │ [ ] Build responsive layout @Varun  📅 Nov 10│  │
│  │ [ ] Create footer design    @John   📅 Nov 12│  │
│  │ [ ] Mobile optimization     @Riya   ⚠️ Overdue│ │
│  │                                        [+ Add]│  │
│  └──────────────────────────────────────────────┘  │
│                                                      │
│  Development Tasks ──────────────────── 1/3         │
│  ┌──────────────────────────────────────────────┐  │
│  │ ✅ Set up development environment  @Varun    │  │
│  │ [ ] Implement authentication       @Varun    │  │
│  │ [ ] Build API endpoints            @John     │  │
│  │                                        [+ Add]│  │
│  └──────────────────────────────────────────────┘  │
│                                                      │
└─────────────────────────────────────────────────────┘
```

**New Task Form:**
```
┌─────────────────────────────────────┐
│  Add Task                           │
├─────────────────────────────────────┤
│                                      │
│  Task Name *                        │
│  [___________________________]      │
│                                      │
│  Description                        │
│  [___________________________]      │
│  [___________________________]      │
│                                      │
│  Assign To                          │
│  ☑ Varun   ☐ Riya   ☐ John         │
│                                      │
│  Due Date                           │
│  [📅 Nov 10, 2025______]           │
│                                      │
│         [Cancel]  [Add Task]        │
└─────────────────────────────────────┘
```

**Task Detail Modal:**
```
┌─────────────────────────────────────────────────────┐
│  [ ] Build responsive layout           [Edit] [Del] │
├─────────────────────────────────────────────────────┤
│                                                      │
│  📝 Description:                                    │
│  Create responsive CSS for all screen sizes         │
│  (mobile, tablet, desktop)                          │
│                                                      │
│  👤 Assigned To: Varun Bhatt                        │
│  📅 Due: November 10, 2025                          │
│  📂 List: Design Tasks                              │
│  ⏰ Created: Nov 5, 2025 by Riya                    │
│                                                      │
│  ─────────────────────────────────────────────      │
│                                                      │
│               [Mark as Complete]                     │
│                                                      │
└─────────────────────────────────────────────────────┘
```

---

### 6. **Docs** (Document Management)

#### User Stories
- As a user, I can create documents with rich text
- As a user, I can edit documents collaboratively
- As a user, I can organize docs in folders
- As a user, I can see doc version history
- As a user, I can search through documents

#### Data Model
```python
DocFolder {
    id: ObjectId
    project_id: ObjectId (ref: Project)
    name: String (required)
    parent_folder_id: ObjectId (ref: DocFolder, optional)
    position: Integer
    created_at: DateTime
}

Doc {
    id: ObjectId
    project_id: ObjectId (ref: Project)
    folder_id: ObjectId (ref: DocFolder, optional)
    title: String (required, max 200 chars)
    content: Text (rich text HTML/Markdown)
    author_id: ObjectId (ref: User)
    last_edited_by: ObjectId (ref: User)
    created_at: DateTime
    updated_at: DateTime
    position: Integer
}

DocVersion {
    id: ObjectId
    doc_id: ObjectId (ref: Doc)
    content: Text
    edited_by: ObjectId (ref: User)
    created_at: DateTime
    version_number: Integer
}
```

#### API Endpoints
```
# Folders
GET    /api/projects/{id}/doc-folders          - List folders
POST   /api/projects/{id}/doc-folders          - Create folder
PATCH  /api/doc-folders/{id}                   - Update folder
DELETE /api/doc-folders/{id}                   - Delete folder

# Documents
GET    /api/projects/{id}/docs                 - List all docs
GET    /api/projects/{id}/docs?folder={id}     - Docs in folder
POST   /api/projects/{id}/docs                 - Create doc
GET    /api/docs/{id}                          - Get doc
PATCH  /api/docs/{id}                          - Update doc
DELETE /api/docs/{id}                          - Delete doc

# Versions
GET    /api/docs/{id}/versions                 - Get version history
GET    /api/docs/{id}/versions/{version}       - Get specific version
POST   /api/docs/{id}/restore/{version}        - Restore version
```

#### Business Rules
- Docs can be organized in folders (optional)
- Folders can be nested (max 3 levels)
- Auto-save every 30 seconds while editing
- Save version on every manual save
- Keep last 10 versions per document
- Rich text editor with formatting options
- Any member can create/edit any doc

#### Editor Features
- **Formatting**: Bold, italic, underline, strikethrough
- **Structure**: Headings (H1, H2, H3), lists, quotes
- **Media**: Images, links, code blocks
- **Tables**: Basic table support
- **Auto-save**: Save draft automatically
- **Collaborative**: Show who's currently viewing (future)

#### UI Components
**Docs Library:**
```
┌─────────────────────────────────────────────────────┐
│  Docs                 [🔍 Search] [+ New Doc]       │
├─────┬───────────────────────────────────────────────┤
│     │                                                │
│ 📁  │ 📄 API Documentation          Updated 2h ago  │
│All  │ 📄 Design System Guide        Updated 1d ago  │
│     │                                                │
│ 📁  │ 📁 Meeting Notes (3 docs)                     │
│Tech │   📄 Sprint Planning          Updated 2d ago  │
│Spec │   📄 Client Kickoff           Updated 1w ago  │
│     │   📄 Team Retro               Updated 1w ago  │
│ 📁  │                                                │
│Dsgn │ 📁 Design Specs (2 docs)                      │
│     │   📄 Color Palette            Updated 3d ago  │
│     │   📄 Typography Guide         Updated 5d ago  │
│     │                                                │
└─────┴───────────────────────────────────────────────┘
```

**Doc Editor:**
```
┌─────────────────────────────────────────────────────┐
│  ← Back to Docs          API Documentation          │
│  Auto-saved 2 minutes ago       [Save] [Versions]   │
├─────────────────────────────────────────────────────┤
│  B I U S | H1 H2 H3 | • 1. | 🔗 📷 </> | Table    │
├─────────────────────────────────────────────────────┤
│                                                      │
│  # API Documentation                                │
│                                                      │
│  ## Authentication                                  │
│                                                      │
│  All API requests require authentication via JWT:  │
│                                                      │
│  ```                                                │
│  Authorization: Bearer <token>                      │
│  ```                                                │
│                                                      │
│  ## Endpoints                                       │
│                                                      │
│  ### GET /api/projects                              │
│  Returns list of all projects...                    │
│                                                      │
│                                                      │
└─────────────────────────────────────────────────────┘
```

**Version History:**
```
┌─────────────────────────────────────┐
│  Version History                    │
├─────────────────────────────────────┤
│                                      │
│  Version 5 (Current)                │
│  Edited by Varun • 2 hours ago      │
│  [View]                             │
│                                      │
│  Version 4                          │
│  Edited by Riya • 1 day ago         │
│  [View] [Restore]                   │
│                                      │
│  Version 3                          │
│  Edited by Varun • 2 days ago       │
│  [View] [Restore]                   │
│                                      │
│  Version 2                          │
│  Edited by John • 3 days ago        │
│  [View] [Restore]                   │
│                                      │
└─────────────────────────────────────┘
```

---

### 7. **Files** (File Storage)

#### User Stories
- As a user, I can upload files to the project
- As a user, I can organize files in folders
- As a user, I can download files
- As a user, I can preview images and PDFs
- As a user, I can delete files I uploaded

#### Data Model
```python
FileFolder {
    id: ObjectId
    project_id: ObjectId (ref: Project)
    name: String (required)
    parent_folder_id: ObjectId (ref: FileFolder, optional)
    created_at: DateTime
}

File {
    id: ObjectId
    project_id: ObjectId (ref: Project)
    folder_id: ObjectId (ref: FileFolder, optional)
    original_name: String (required)
    stored_name: String (UUID + extension)
    file_type: String (MIME type)
    file_size: Integer (bytes)
    uploader_id: ObjectId (ref: User)
    description: String (optional)
    uploaded_at: DateTime
}
```

#### API Endpoints
```
# Folders
GET    /api/projects/{id}/file-folders         - List folders
POST   /api/projects/{id}/file-folders         - Create folder
PATCH  /api/file-folders/{id}                  - Rename folder
DELETE /api/file-folders/{id}                  - Delete folder

# Files
GET    /api/projects/{id}/files                - List files
GET    /api/projects/{id}/files?folder={id}    - Files in folder
POST   /api/projects/{id}/files                - Upload file
GET    /api/files/{id}                         - Get file metadata
GET    /api/files/{id}/download                - Download file
GET    /api/files/{id}/preview                 - Preview file
DELETE /api/files/{id}                         - Delete file
```

#### Business Rules
- **Allowed File Types**:
  - Documents: PDF, DOC, DOCX, XLS, XLSX, PPT, PPTX, TXT, MD
  - Images: PNG, JPG, JPEG, GIF, SVG
  - Archives: ZIP, RAR
  - Code: JS, PY, HTML, CSS, JSON, XML
- **File Size Limit**: 50 MB per file (MVP), 500 MB per project
- Any member can upload/download files
- Only uploader can delete their own files
- Deleting folder moves files to root
- Generate thumbnails for images automatically

#### Storage Strategy (MVP)
```python
# Local file system structure
uploads/
  └── projects/
        └── {project_id}/
              ├── {uuid1}.png
              ├── {uuid2}.pdf
              ├── {uuid3}.docx
              └── thumbnails/
                    ├── {uuid1}_thumb.png
                    └── ...
```

#### UI Components
**File Browser:**
```
┌─────────────────────────────────────────────────────┐
│  Files         Path: / Design Assets     [Upload]   │
├─────┬───────────────────────────────────────────────┤
│     │  Name              Size    Uploaded    By     │
│ 📁  │  ───────────────────────────────────────────  │
│All  │  📁 Design Mockups                            │
│     │  📁 Client Files                              │
│ 📁  │  📁 Documents                                 │
│Dsgn │                                                │
│     │  🖼️ header_v2.png    2.3 MB  2h ago   Riya   │
│ 📁  │  🖼️ logo_final.svg   45 KB   1d ago   John   │
│Docs │  📄 requirements.pdf 1.8 MB  3d ago   Varun  │
│     │  📄 contract.docx    245 KB  1w ago   Varun  │
│     │                                                │
└─────┴───────────────────────────────────────────────┘
```

**Upload Modal:**
```
┌─────────────────────────────────────┐
│  Upload Files                       │
├─────────────────────────────────────┤
│                                      │
│  ┌───────────────────────────────┐ │
│  │  Drag files here              │ │
│  │  or click to browse           │ │
│  │                                │ │
│  │  Max 50 MB per file           │ │
│  └───────────────────────────────┘ │
│                                      │
│  Upload to folder:                  │
│  [Design Assets ▼]                  │
│                                      │
│  Files to upload:                   │
│  • header_design.png (2.3 MB)       │
│  • mockup_final.pdf (1.5 MB)        │
│                                      │
│         [Cancel]  [Upload Files]    │
└─────────────────────────────────────┘
```

**File Preview:**
```
┌─────────────────────────────────────────────────────┐
│  header_v2.png                          [✕ Close]   │
├─────────────────────────────────────────────────────┤
│                                                      │
│              [Image Preview Display]                │
│                                                      │
│                                                      │
│  ─────────────────────────────────────────────      │
│  Uploaded by: Riya Sharma                           │
│  Size: 2.3 MB                                       │
│  Uploaded: 2 hours ago                              │
│                                                      │
│  [⬇ Download]  [🗑️ Delete]                         │
│                                                      │
└─────────────────────────────────────────────────────┘
```

---

### 8. **Chat** (Real-Time Communication)

#### User Stories
- As a user, I can send instant messages to team
- As a user, I can see messages in real-time
- As a user, I can see who's online
- As a user, I can share files in chat
- As a user, I can see message history

#### Data Model
```python
ChatMessage {
    id: ObjectId
    project_id: ObjectId (ref: Project)
    sender_id: ObjectId (ref: User)
    content: String (required, max 2000 chars)
    message_type: Enum["text", "file", "system"]
    file_id: ObjectId (ref: File, optional)
    created_at: DateTime
    edited: Boolean (default: false)
}

UserPresence {
    user_id: ObjectId (ref: User)
    project_id: ObjectId (ref: Project)
    status: Enum["online", "away", "offline"]
    last_seen: DateTime
}
```

#### API Endpoints
```
# REST endpoints for history
GET    /api/projects/{id}/chat/messages        - Get message history
POST   /api/projects/{id}/chat/messages        - Send message (fallback)
DELETE /api/chat/messages/{id}                 - Delete message

# WebSocket events
CONNECT    ws://api.example.com/ws/{project_id}
SEND       {"type": "message", "content": "..."}
RECEIVE    {"type": "message", "data": {...}}
RECEIVE    {"type": "user_joined", "user": {...}}
RECEIVE    {"type": "user_left", "user": {...}}
RECEIVE    {"type": "typing", "user": {...}}
```

#### WebSocket Implementation
```python
# Connection flow
1. Client connects: ws://api/ws/{project_id}?token={jwt}
2. Server validates token
3. Server adds to project room
4. Server broadcasts "user_joined" to room
5. Client receives message history
6. Real-time messaging begins

# Message flow
1. User types message, presses enter
2. Client emits "send_message" event
3. Server validates and saves to DB
4. Server broadcasts to all connected users
5. All clients receive and display message
```

#### Business Rules
- Messages load last 50 on initial connect
- Infinite scroll loads older messages
- Messages sent via WebSocket
- Fallback to REST if WebSocket fails
- Online status updated every 30 seconds
- "Away" after 5 minutes of inactivity
- Message editing allowed within 5 minutes
- File sharing via upload then share link in chat

#### UI Components
**Chat Interface:**
```
┌─────────────────────────────────────────────────────┐
│  Chat                 Online (3): Varun, Riya, John │
├─────────────────────────────────────────────────────┤
│                                                      │
│  ─── Nov 8, 2025 ────                              │
│                                                      │
│  Riya Sharma                           10:30 AM     │
│  Hey team, homepage design is ready! ✅             │
│                                                      │
│  Varun Bhatt (You)                     10:32 AM     │
│  Awesome! Can you upload it to Files?               │
│                                                      │
│  Riya Sharma                           10:33 AM     │
│  Done! Check Design Assets folder                   │
│  📎 header_design.png                               │
│                                                      │
│  John Doe                              10:45 AM     │
│  Looking great! Let's review in the meeting         │
│                                                      │
│  ─── Today ────                                     │
│                                                      │
│  Varun Bhatt (You)                     9:15 AM      │
│  Good morning! Ready for standup?                   │
│                                                      │
├─────────────────────────────────────────────────────┤
│  [Type a message...____________] [📎] [Send]        │
└─────────────────────────────────────────────────────┘
```

**Online Status Indicator:**
```
┌─────────────────────────────────┐
│  Team Members                   │
├─────────────────────────────────┤
│  🟢 Varun Bhatt (You)           │
│  🟢 Riya Sharma                 │
│  🟢 John Doe                    │
│  ⚫ Alice Smith (Offline)       │
└─────────────────────────────────┘
```

#### Technical Implementation Notes
**WebSocket Library Options:**
- **FastAPI**: Built-in WebSocket support
- **Socket.IO**: Feature-rich, fallback support
- **Django Channels**: For Django backend
- **Recommendation**: FastAPI WebSockets for MVP

**Message Storage:**
- Store all messages in database
- Load recent 50 on connect
- Lazy load older messages on scroll
- Consider pagination (50 messages per page)

**Offline Handling:**
- Queue messages when offline
- Send when reconnected
- Show "Sending..." indicator
- Retry failed messages

---

## 🗄️ Complete Database Schema

### Collections Summary
```
users                  - User accounts
projects               - Project containers
project_members        - Project membership
messages               - Message board posts
message_comments       - Comments on messages
todo_lists             - Task list groups
todos                  - Individual tasks
doc_folders            - Document folders
docs                   - Documents
doc_versions           - Document version history
file_folders           - File folders
files                  - Uploaded files
chat_messages          - Chat messages
user_presence          - Online/offline status
```

### Relationships Diagram
```
User ──────┬─── creates ───> Project
           │
           ├─── member_of ─> ProjectMember ─> Project
           │
           ├─── posts ─────> Message ──────> Project
           │
           ├─── comments ──> MessageComment ─> Message
           │
           ├─── assigned ──> Todo ──────────> Project
           │
           ├─── creates ───> Doc ───────────> Project
           │
           ├─── uploads ───> File ──────────> Project
           │
           └─── sends ─────> ChatMessage ───> Project
```

---

## 🔌 API Architecture

### REST API Endpoints Summary

```
Authentication:
  POST   /api/auth/register
  POST   /api/auth/login
  POST   /api/auth/logout
  GET    /api/auth/me

Projects:
  GET    /api/projects
  POST   /api/projects
  GET    /api/projects/{id}
  PATCH  /api/projects/{id}
  DELETE /api/projects/{id}

Project Members:
  GET    /api/projects/{id}/members
  POST   /api/projects/{id}/members
  DELETE /api/projects/{id}/members/{user_id}

Messages:
  GET    /api/projects/{id}/messages
  POST   /api/projects/{id}/messages
  GET    /api/projects/{id}/messages/{msg_id}
  PATCH  /api/projects/{id}/messages/{msg_id}
  DELETE /api/projects/{id}/messages/{msg_id}

Message Comments:
  GET    /api/messages/{id}/comments
  POST   /api/messages/{id}/comments
  PATCH  /api/comments/{id}
  DELETE /api/comments/{id}

To-Dos:
  GET    /api/projects/{id}/todo-lists
  POST   /api/projects/{id}/todo-lists
  PATCH  /api/todo-lists/{id}
  DELETE /api/todo-lists/{id}
  GET    /api/todo-lists/{id}/todos
  POST   /api/todo-lists/{id}/todos
  PATCH  /api/todos/{id}
  DELETE /api/todos/{id}
  POST   /api/todos/{id}/complete

Docs:
  GET    /api/projects/{id}/docs
  POST   /api/projects/{id}/docs
  GET    /api/docs/{id}
  PATCH  /api/docs/{id}
  DELETE /api/docs/{id}
  GET    /api/docs/{id}/versions

Files:
  GET    /api/projects/{id}/files
  POST   /api/projects/{id}/files
  GET    /api/files/{id}
  GET    /api/files/{id}/download
  DELETE /api/files/{id}

Chat:
  GET    /api/projects/{id}/chat/messages
  WebSocket: ws://api/ws/{project_id}
```

### Request/Response Examples

**Create Project:**
```json
POST /api/projects
{
  "name": "Website Redesign",
  "description": "Complete homepage redesign project",
  "color": "#4A90E2"
}

Response 201:
{
  "id": "507f1f77bcf86cd799439011",
  "name": "Website Redesign",
  "description": "Complete homepage redesign project",
  "color": "#4A90E2",
  "creator_id": "507f1f77bcf86cd799439012",
  "status": "active",
  "created_at": "2025-11-08T10:30:00Z",
  "updated_at": "2025-11-08T10:30:00Z"
}
```

**Add Project Member:**
```json
POST /api/projects/507f1f77bcf86cd799439011/members
{
  "email": "riya@example.com"
}

Response 201:
{
  "id": "507f1f77bcf86cd799439013",
  "project_id": "507f1f77bcf86cd799439011",
  "user": {
    "id": "507f1f77bcf86cd799439014",
    "email": "riya@example.com",
    "full_name": "Riya Sharma",
    "avatar_url": null
  },
  "joined_at": "2025-11-08T11:00:00Z"
}
```

**Create Todo:**
```json
POST /api/todo-lists/507f1f77bcf86cd799439015/todos
{
  "title": "Create responsive layout",
  "description": "Build mobile-first responsive CSS",
  "assigned_to": ["507f1f77bcf86cd799439012"],
  "due_date": "2025-11-10T23:59:59Z"
}

Response 201:
{
  "id": "507f1f77bcf86cd799439016",
  "list_id": "507f1f77bcf86cd799439015",
  "project_id": "507f1f77bcf86cd799439011",
  "title": "Create responsive layout",
  "description": "Build mobile-first responsive CSS",
  "assigned_to": [
    {
      "id": "507f1f77bcf86cd799439012",
      "full_name": "Varun Bhatt"
    }
  ],
  "due_date": "2025-11-10T23:59:59Z",
  "completed": false,
  "created_at": "2025-11-08T11:15:00Z"
}
```

---

## 🎨 Frontend Architecture

### Technology Stack Recommendations

**Framework:** React with Next.js
- ✅ Fast development
- ✅ Built-in routing
- ✅ API routes for simple backend needs
- ✅ Great developer experience

**State Management:**
- **React Context** for global state (auth, user)
- **TanStack Query** (React Query) for server state
- **Zustand** for client state (optional)

**UI Framework:**
- **Tailwind CSS** for styling
- **shadcn/ui** for components
- **Radix UI** for accessibility

**Real-Time:**
- **Socket.IO Client** or native WebSocket

**Form Handling:**
- **React Hook Form** + Zod validation

**Rich Text Editor:**
- **Tiptap** or **Lexical**

### Folder Structure
```
frontend/
├── src/
│   ├── app/                 # Next.js app router
│   │   ├── (auth)/
│   │   │   ├── login/
│   │   │   └── register/
│   │   ├── projects/
│   │   │   ├── [id]/
│   │   │   │   ├── dashboard/
│   │   │   │   ├── messages/
│   │   │   │   ├── todos/
│   │   │   │   ├── docs/
│   │   │   │   ├── files/
│   │   │   │   └── chat/
│   │   │   └── page.tsx
│   │   └── layout.tsx
│   ├── components/
│   │   ├── ui/              # shadcn components
│   │   ├── projects/
│   │   ├── messages/
│   │   ├── todos/
│   │   ├── docs/
│   │   ├── files/
│   │   └── chat/
│   ├── hooks/
│   │   ├── useAuth.ts
│   │   ├── useProjects.ts
│   │   ├── useWebSocket.ts
│   │   └── ...
│   ├── lib/
│   │   ├── api.ts           # API client
│   │   ├── websocket.ts
│   │   └── utils.ts
│   ├── types/
│   │   └── index.ts
│   └── providers/
│       └── AuthProvider.tsx
├── public/
└── package.json
```

### Key Components

**Layout Components:**
- `ProjectLayout` - Sidebar navigation for project pages
- `DashboardLayout` - Global dashboard layout
- `AuthLayout` - Login/register pages

**Feature Components:**
- `ProjectCard` - Project list item
- `MessageCard` - Message board item
- `TodoList` - Todo list with items
- `ChatWindow` - Real-time chat interface
- `DocEditor` - Rich text document editor
- `FileUploader` - Drag-drop file upload

---

## 🔐 Authentication & Security

### Authentication Flow

```
1. Registration:
   User → POST /api/auth/register → Create user → Return JWT

2. Login:
   User → POST /api/auth/login → Validate credentials → Return JWT

3. Protected Requests:
   Client → Include JWT in Authorization header
   Server → Validate JWT → Process request

4. Token Refresh:
   JWT expires in 24 hours
   Refresh token valid for 7 days
```

### Security Checklist
- ✅ Password hashing (bcrypt)
- ✅ JWT tokens for authentication
- ✅ HTTPS only in production
- ✅ CORS configuration
- ✅ Rate limiting on auth endpoints
- ✅ Input validation and sanitization
- ✅ File upload validation
- ✅ SQL injection prevention (parameterized queries)
- ✅ XSS prevention (escape output)
- ✅ CSRF protection

---

## 📱 Development Phases

### Phase 1: Foundation (Week 1-2)
**Backend:**
- ✅ Project setup (FastAPI + MongoDB)
- ✅ User authentication (register, login)
- ✅ Projects CRUD
- ✅ Project members management
- ✅ Basic database models

**Frontend:**
- ✅ Next.js setup
- ✅ Login/register pages
- ✅ Projects list page
- ✅ Create project modal
- ✅ Project detail page shell

**Deliverable:** Users can create accounts, create projects, add members

---

### Phase 2: Messages & To-Dos (Week 3-4)
**Backend:**
- ✅ Message board endpoints
- ✅ Message comments endpoints
- ✅ Todo lists and todos endpoints
- ✅ Task completion logic

**Frontend:**
- ✅ Message board UI
- ✅ Post message form
- ✅ Comments section
- ✅ Todo lists UI
- ✅ Add/complete tasks
- ✅ Task assignment

**Deliverable:** Full messaging and task management

---

### Phase 3: Docs & Files (Week 5-6)
**Backend:**
- ✅ Document CRUD endpoints
- ✅ Document versioning
- ✅ File upload/download endpoints
- ✅ File storage implementation
- ✅ Folder management

**Frontend:**
- ✅ Rich text doc editor
- ✅ Document list/folders
- ✅ Version history UI
- ✅ File upload component
- ✅ File browser
- ✅ File preview

**Deliverable:** Document editing and file management

---

### Phase 4: Chat & Dashboard (Week 7-8)
**Backend:**
- ✅ WebSocket implementation
- ✅ Chat message endpoints
- ✅ User presence tracking
- ✅ Dashboard aggregation endpoints

**Frontend:**
- ✅ Real-time chat UI
- ✅ WebSocket connection
- ✅ Online status indicators
- ✅ Project dashboard
- ✅ Activity widgets

**Deliverable:** Real-time chat and complete dashboard

---

### Phase 5: Polish & Testing (Week 9-10)
- ✅ Bug fixes
- ✅ Performance optimization
- ✅ Mobile responsiveness
- ✅ User testing
- ✅ Documentation
- ✅ Deployment preparation

**Deliverable:** Production-ready MVP

---

## 🚀 Deployment Strategy

### Backend Deployment
**Options:**
- **Render** (easiest, free tier)
- **Railway** (modern, simple)
- **AWS EC2** (most control)
- **Digital Ocean** (good balance)

**Recommended:** Render for MVP

### Database Hosting
**MongoDB Atlas** (recommended)
- ✅ Free tier (512 MB)
- ✅ Automatic backups
- ✅ Easy scaling

### Frontend Deployment
**Vercel** (recommended for Next.js)
- ✅ Zero config deployment
- ✅ Automatic HTTPS
- ✅ CDN included
- ✅ Free tier available

### File Storage
**MVP:** Local file system on server
**Production:** AWS S3 or Cloudinary

---

## 📊 Success Metrics

### MVP Launch Criteria
- ✅ Users can register and login
- ✅ Projects can be created and managed
- ✅ Members can be added to projects
- ✅ Messages can be posted and commented
- ✅ Tasks can be created and completed
- ✅ Documents can be created and edited
- ✅ Files can be uploaded and downloaded
- ✅ Chat works in real-time
- ✅ Dashboard shows project overview
- ✅ Mobile responsive
- ✅ No critical bugs

### Performance Targets
- Page load < 3 seconds
- API response time < 500ms (p95)
- Chat message latency < 100ms
- File upload supports 50 MB files
- Supports 10 concurrent users (MVP)

---

## 🔄 Future Enhancements (Post-MVP)

### Phase 2 Features
- User roles and permissions (Admin, Member, Guest)
- Calendar and event scheduling
- Email notifications
- Search functionality
- Activity log
- Dark mode

### Phase 3 Features
- Task comments and subtasks
- Document collaboration (real-time co-editing)
- File versioning
- @mentions in chat and messages
- Mobile apps (React Native)
- Integrations (Slack, Google Drive)

---

## 📝 Summary

### What You're Building
A **simplified Basecamp clone** with:
- Project organization
- Team collaboration
- Task management
- Document editing
- File sharing
- Real-time chat

### Core Value Proposition
**All-in-one workspace for small teams to collaborate on projects**

### Key Differentiators (Future)
- Simple, no-clutter interface
- Fast real-time updates
- Easy member management
- Integrated docs, files, and chat
- Affordable pricing (future)

### MVP Timeline: 10 Weeks
- Weeks 1-2: Foundation
- Weeks 3-4: Messages & To-Dos
- Weeks 5-6: Docs & Files
- Weeks 7-8: Chat & Dashboard
- Weeks 9-10: Polish & Testing

### Tech Stack
- **Backend:** FastAPI + MongoDB
- **Frontend:** Next.js + React + Tailwind
- **Real-Time:** WebSockets
- **Deployment:** Vercel (frontend) + Render (backend)

---

## ✅ Next Steps

1. **Review this document** - Ensure alignment with vision
2. **Set up development environment** - Backend and frontend
3. **Create database schema** - Implement models in MongoDB
4. **Build authentication** - First feature to implement
5. **Start Phase 1** - Projects module and members
6. **Iterate weekly** - Review progress and adjust

---

**This MVP focuses on core collaboration features while maintaining clean architecture for future expansion. Ready to start building!** 🚀
