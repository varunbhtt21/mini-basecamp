# Mini Basecamp V1 - Implementation Plan

## 📋 Overview

This document tracks the bottom-up implementation of Mini Basecamp backend following **Domain-Driven Design (DDD)** principles. Each feature is built in layers: Models → Services → Routers, ensuring maintainability, scalability, and ease of debugging.

---

## 🎯 Implementation Strategy

### Bottom-Up Approach
1. **Foundation Layer**: Shared models, base classes, utilities
2. **Domain Layer**: Domain-specific models and entities
3. **Service Layer**: Business logic for each domain
4. **Router Layer**: API endpoints for each domain
5. **Integration**: Connect all layers and test

### DDD Principles
- **Domain Isolation**: Each domain is independent
- **Service Layer Pattern**: Business logic separated from API handlers
- **Dependency Injection**: Loose coupling between layers
- **Single Responsibility**: Each module has one clear purpose

---

## 📦 Phase 1: Foundation & Authentication (Week 1-2)

### ✅ Task 1.1: Foundation Setup
**Status**: ✅ COMPLETED

- [x] Project structure created
- [x] Core configuration (settings, security)
- [x] Database connection setup
- [x] Base models and shared utilities
- [x] Environment files configured

---

### ✅ Task 1.2: User Domain - Models
**Status**: COMPLETED
**Priority**: HIGH
**Actual Time**: 1.5 hours

**Subtasks**:
- [x] Create `app/models/user/entities.py`
  - [x] User entity (id, email, password_hash, full_name, avatar_url)
  - [x] Add unique index on email
  - [x] Add relationship fields for projects
- [x] Create `app/models/user/schemas.py`
  - [x] UserRegister schema (email, password, full_name)
  - [x] UserLogin schema (email, password)
  - [x] UserResponse schema (id, email, full_name, avatar_url, created_at)
  - [x] UserUpdate schema (full_name, avatar_url)
  - [x] Token schema (access_token, token_type)

**Acceptance Criteria**:
- [x] User model can be imported without errors
- [x] All fields have proper types and constraints
- [x] Password is never exposed in response schemas

**Files Created**:
- `app/models/user/entities.py` ✅
- `app/models/user/schemas.py` ✅
- `app/models/user/__init__.py` ✅

---

### ✅ Task 1.3: User Domain - Service Layer
**Status**: COMPLETED
**Priority**: HIGH
**Actual Time**: 2 hours

**Subtasks**:
- [x] Create `app/services/user/user_service.py`
  - [x] `create_user()` - Register new user with password hashing
  - [x] `authenticate_user()` - Validate credentials
  - [x] `get_user_by_id()` - Fetch user by ID
  - [x] `get_user_by_email()` - Fetch user by email
  - [x] `update_user()` - Update user profile
  - [x] Add proper error handling (user exists, invalid credentials)
- [x] Create `app/services/user/auth_service.py`
  - [x] `create_token_for_user()` - Generate JWT
  - [x] `get_current_user()` - Dependency for protected routes
  - [x] `get_current_active_user()` - Ensure user is active

**Acceptance Criteria**:
- [x] Service methods are async
- [x] Passwords are hashed using bcrypt
- [x] JWT tokens are properly generated and validated
- [x] Database queries use async SQLAlchemy

**Files Created**:
- `app/services/user/user_service.py` ✅
- `app/services/user/auth_service.py` ✅
- `app/services/user/__init__.py` ✅

---

### ✅ Task 1.4: User Domain - Router Layer
**Status**: COMPLETED
**Priority**: HIGH
**Actual Time**: 1.5 hours

**Subtasks**:
- [x] Create `app/routers/user/auth_router.py`
  - [x] POST `/api/auth/register` - User registration
  - [x] POST `/api/auth/login` - User login
  - [x] POST `/api/auth/login/form` - OAuth2 login for Swagger UI
  - [x] GET `/api/auth/me` - Get current user (protected)
  - [x] POST `/api/auth/logout` - Logout (clear token client-side)
- [x] Create `app/routers/user/user_router.py`
  - [x] GET `/api/users/{id}` - Get user by ID
  - [x] PATCH `/api/users/{id}` - Update user profile
  - [x] GET `/api/users/` - List users (for member search)
  - [x] GET `/api/users/search/{email}` - Search user by email
- [x] Register routers in `app/main.py`

**Acceptance Criteria**:
- [x] All endpoints return proper HTTP status codes
- [x] Protected endpoints require valid JWT
- [x] Input validation using Pydantic schemas
- [x] Proper error responses (400, 401, 404, 500)

**Files Created**:
- `app/routers/user/auth_router.py` ✅
- `app/routers/user/user_router.py` ✅
- `app/routers/user/__init__.py` ✅
- `app/main.py` (updated) ✅

---

### ✅ Task 1.5: Authentication Dependencies
**Status**: COMPLETED
**Priority**: HIGH
**Actual Time**: 0.5 hours

**Subtasks**:
- [x] Create `app/core/dependencies.py`
  - [x] `get_current_user()` - Extract user from JWT token
  - [x] `get_current_active_user()` - Ensure user is active
  - [x] Add to dependency injection system
- [x] Dependencies integrated in auth_service.py

**Acceptance Criteria**:
- [x] Dependencies can be used in route handlers
- [x] Invalid tokens return 401 Unauthorized
- [x] Missing tokens return 401 Unauthorized

**Files Created**:
- `app/core/dependencies.py` ✅

---

## 📦 Phase 2: Project Domain (Week 2)

### ✅ Task 2.1: Project Domain - Models
**Status**: ✅ COMPLETED
**Priority**: HIGH
**Actual Time**: 2 hours

**Subtasks**:
- [x] Create `app/models/project/entities.py`
  - [x] Project entity (id, name, description, creator_id, status, color)
  - [x] ProjectMember entity (id, project_id, user_id, added_by, joined_at)
  - [x] Add relationships (creator, members)
  - [x] Add indexes for queries
- [x] Create `app/models/project/schemas.py`
  - [x] ProjectCreate schema (name, description, color)
  - [x] ProjectUpdate schema (name, description, color, status)
  - [x] ProjectResponse schema (include creator, member_count)
  - [x] ProjectMemberAdd schema (email)
  - [x] ProjectMemberResponse schema
  - [x] ProjectWithMembers schema (full member list)

**Acceptance Criteria**:
- [x] Project can have multiple members
- [x] Creator is automatically added as member
- [x] Status enum (active, archived) works correctly
- [x] Cascade deletes configured properly

**Files Created**:
- `app/models/project/entities.py` ✅
- `app/models/project/schemas.py` ✅
- `app/models/project/__init__.py` ✅

---

### ✅ Task 2.2: Project Domain - Service Layer
**Status**: ✅ COMPLETED
**Priority**: HIGH
**Actual Time**: 3 hours

**Subtasks**:
- [x] Create `app/services/project/project_service.py`
  - [x] `create_project()` - Create project and add creator as member
  - [x] `get_user_projects()` - List projects where user is member
  - [x] `get_project_by_id()` - Fetch project with members
  - [x] `update_project()` - Update project details
  - [x] `delete_project()` - Delete project and all related data
  - [x] `archive_project()` / `unarchive_project()` - Archive/unarchive project
  - [x] `get_member_count()` - Get count of project members
- [x] Create `app/services/project/member_service.py`
  - [x] `add_member()` - Add user to project by email
  - [x] `remove_member()` - Remove user from project
  - [x] `get_project_members()` - List all members
  - [x] `is_member()` - Check if user is project member
  - [x] `is_creator()` - Check if user is project creator
  - [x] `require_membership()` - Permission guard for members
  - [x] `require_creator()` - Permission guard for creator

**Acceptance Criteria**:
- [x] Only members can access project
- [x] Only creator can delete project
- [x] Deleting project cascades to all related data
- [x] Adding member checks if user exists
- [x] Cannot remove project creator

**Files Created**:
- `app/services/project/project_service.py` ✅
- `app/services/project/member_service.py` ✅
- `app/services/project/__init__.py` ✅

---

### ✅ Task 2.3: Project Domain - Router Layer
**Status**: ✅ COMPLETED
**Priority**: HIGH
**Actual Time**: 2.5 hours

**Subtasks**:
- [x] Create `app/routers/project/project_router.py`
  - [x] POST `/api/projects` - Create project
  - [x] GET `/api/projects` - List user's projects
  - [x] GET `/api/projects/{id}` - Get project details
  - [x] PATCH `/api/projects/{id}` - Update project
  - [x] DELETE `/api/projects/{id}` - Delete project
  - [x] POST `/api/projects/{id}/archive` - Archive project
  - [x] POST `/api/projects/{id}/unarchive` - Unarchive project
- [x] Create `app/routers/project/member_router.py`
  - [x] GET `/api/projects/{id}/members` - List members
  - [x] POST `/api/projects/{id}/members` - Add member by email
  - [x] DELETE `/api/projects/{id}/members/{user_id}` - Remove member
- [x] Register routers in `app/main.py`

**Acceptance Criteria**:
- [x] All endpoints check project membership
- [x] Creator-only endpoints enforce creator check
- [x] Proper error messages for unauthorized access
- [x] Member count included in responses

**Files Created**:
- `app/routers/project/project_router.py` ✅
- `app/routers/project/member_router.py` ✅
- `app/routers/project/__init__.py` ✅
- `app/main.py` (updated) ✅

---

## 📦 Phase 3: Message Board Domain (Week 3)

### 🔲 Task 3.1: Message Domain - Models
**Status**: PENDING
**Priority**: MEDIUM
**Estimated Time**: 2 hours

**Subtasks**:
- [ ] Create `app/models/message/entities.py`
  - [ ] Message entity (id, project_id, author_id, title, body, pinned)
  - [ ] MessageComment entity (id, message_id, author_id, content)
  - [ ] Add relationships
  - [ ] Add computed field for comment_count
- [ ] Create `app/models/message/schemas.py`
  - [ ] MessageCreate schema (title, body)
  - [ ] MessageUpdate schema (title, body)
  - [ ] MessageResponse schema (include author, comments_count)
  - [ ] CommentCreate schema (content)
  - [ ] CommentResponse schema (include author)

**Files to Create**:
- `app/models/message/entities.py`
- `app/models/message/schemas.py`

---

### 🔲 Task 3.2: Message Domain - Service Layer
**Status**: PENDING
**Priority**: MEDIUM
**Estimated Time**: 3 hours

**Subtasks**:
- [ ] Create `app/services/message/message_service.py`
  - [ ] `create_message()` - Create message in project
  - [ ] `get_project_messages()` - List messages (pinned first)
  - [ ] `get_message_by_id()` - Get message with comments
  - [ ] `update_message()` - Update message (author only)
  - [ ] `delete_message()` - Delete message and comments
  - [ ] `toggle_pin()` - Pin/unpin message
- [ ] Create `app/services/message/comment_service.py`
  - [ ] `create_comment()` - Add comment to message
  - [ ] `get_message_comments()` - List comments
  - [ ] `update_comment()` - Update comment (author only)
  - [ ] `delete_comment()` - Delete comment

**Files to Create**:
- `app/services/message/message_service.py`
- `app/services/message/comment_service.py`

---

### 🔲 Task 3.3: Message Domain - Router Layer
**Status**: PENDING
**Priority**: MEDIUM
**Estimated Time**: 2 hours

**Subtasks**:
- [ ] Create `app/routers/message/message_router.py`
  - [ ] GET `/api/projects/{id}/messages` - List messages
  - [ ] POST `/api/projects/{id}/messages` - Create message
  - [ ] GET `/api/projects/{id}/messages/{msg_id}` - Get message
  - [ ] PATCH `/api/projects/{id}/messages/{msg_id}` - Update message
  - [ ] DELETE `/api/projects/{id}/messages/{msg_id}` - Delete message
  - [ ] POST `/api/projects/{id}/messages/{msg_id}/pin` - Toggle pin
- [ ] Create `app/routers/message/comment_router.py`
  - [ ] GET `/api/messages/{id}/comments` - List comments
  - [ ] POST `/api/messages/{id}/comments` - Add comment
  - [ ] PATCH `/api/comments/{id}` - Update comment
  - [ ] DELETE `/api/comments/{id}` - Delete comment

**Files to Create**:
- `app/routers/message/message_router.py`
- `app/routers/message/comment_router.py`

---

## 📦 Phase 4: Todo Domain (Week 4)

### ✅ Task 4.1: Todo Domain - Models
**Status**: ✅ COMPLETED
**Priority**: MEDIUM
**Actual Time**: 2 hours

**Subtasks**:
- [x] Create `app/models/todo/entities.py`
  - [x] TodoList entity (id, project_id, name, description, position)
  - [x] Todo entity (id, list_id, project_id, title, description, due_date, completed, position)
  - [x] todo_assignees association table (many-to-many for assigned_to)
  - [x] Add relationships with cascade deletes
  - [x] Add completion tracking (completed_at, completed_by)
- [x] Create `app/models/todo/schemas.py`
  - [x] TodoListCreate schema
  - [x] TodoListUpdate schema
  - [x] TodoListResponse schema (with todo counts)
  - [x] TodoListWithTodos schema
  - [x] TodoCreate schema (with assigned_to array)
  - [x] TodoUpdate schema
  - [x] TodoResponse schema (include assignees, created_by, completed_by)
  - [x] TodoReorder schema

**Files Created**:
- `app/models/todo/entities.py` ✅
- `app/models/todo/schemas.py` ✅
- `app/models/todo/__init__.py` ✅

---

### ✅ Task 4.2: Todo Domain - Service Layer
**Status**: ✅ COMPLETED
**Priority**: MEDIUM
**Actual Time**: 3.5 hours

**Subtasks**:
- [x] Create `app/services/todo/todolist_service.py`
  - [x] `create_todo_list()` - Create todo list in project
  - [x] `get_project_todo_lists()` - List all todo lists
  - [x] `get_todo_list_by_id()` - Get list with optional todos
  - [x] `update_todo_list()` - Update list details
  - [x] `delete_todo_list()` - Delete list and todos
  - [x] `get_todo_count()` / `get_completed_count()` - Count helpers
- [x] Create `app/services/todo/todo_service.py`
  - [x] `create_todo()` - Create todo with assignments
  - [x] `get_list_todos()` - List todos in list
  - [x] `get_todo_by_id()` - Get todo with relationships
  - [x] `update_todo()` - Update todo details and assignees
  - [x] `toggle_complete()` - Mark complete/incomplete with user tracking
  - [x] `delete_todo()` - Delete todo
  - [x] `reorder_todo()` - Update positions and move between lists
  - [x] `get_user_todos()` - Get todos assigned to user

**Files Created**:
- `app/services/todo/todolist_service.py` ✅
- `app/services/todo/todo_service.py` ✅
- `app/services/todo/__init__.py` ✅

---

### ✅ Task 4.3: Todo Domain - Router Layer
**Status**: ✅ COMPLETED
**Priority**: MEDIUM
**Actual Time**: 2.5 hours

**Subtasks**:
- [x] Create `app/routers/todo/todolist_router.py`
  - [x] POST `/api/projects/{id}/todo-lists` - Create list
  - [x] GET `/api/projects/{id}/todo-lists` - List todo lists
  - [x] GET `/api/todo-lists/{id}` - Get list with todos
  - [x] PATCH `/api/todo-lists/{id}` - Update list
  - [x] DELETE `/api/todo-lists/{id}` - Delete list
- [x] Create `app/routers/todo/todo_router.py`
  - [x] POST `/api/todo-lists/{id}/todos` - Create todo
  - [x] GET `/api/todo-lists/{id}/todos` - List todos
  - [x] GET `/api/projects/{id}/my-todos` - Get user's todos
  - [x] PATCH `/api/todos/{id}` - Update todo
  - [x] POST `/api/todos/{id}/complete` - Toggle completion
  - [x] PATCH `/api/todos/reorder` - Reorder todos
  - [x] DELETE `/api/todos/{id}` - Delete todo
- [x] Register routers in `app/main.py`

**Files Created**:
- `app/routers/todo/todolist_router.py` ✅
- `app/routers/todo/todo_router.py` ✅
- `app/routers/todo/__init__.py` ✅
- `app/main.py` (updated) ✅

---

## 📦 Phase 5: Document Domain (Week 5)

### 🔲 Task 5.1: Doc Domain - Models
**Status**: PENDING
**Priority**: MEDIUM
**Estimated Time**: 2 hours

**Subtasks**:
- [ ] Create `app/models/doc/entities.py`
  - [ ] DocFolder entity (id, project_id, name, parent_folder_id)
  - [ ] Doc entity (id, project_id, folder_id, title, content, author_id, last_edited_by)
  - [ ] DocVersion entity (id, doc_id, content, edited_by, version_number)
  - [ ] Add relationships
- [ ] Create `app/models/doc/schemas.py`
  - [ ] FolderCreate schema
  - [ ] FolderResponse schema
  - [ ] DocCreate schema
  - [ ] DocUpdate schema
  - [ ] DocResponse schema (with author info)
  - [ ] VersionResponse schema

**Files to Create**:
- `app/models/doc/entities.py`
- `app/models/doc/schemas.py`

---

### 🔲 Task 5.2: Doc Domain - Service Layer
**Status**: PENDING
**Priority**: MEDIUM
**Estimated Time**: 4 hours

**Subtasks**:
- [ ] Create `app/services/doc/folder_service.py`
  - [ ] `create_folder()` - Create folder
  - [ ] `get_project_folders()` - List folders
  - [ ] `update_folder()` - Rename folder
  - [ ] `delete_folder()` - Delete folder (move docs to root)
- [ ] Create `app/services/doc/doc_service.py`
  - [ ] `create_doc()` - Create document
  - [ ] `get_project_docs()` - List docs (with folder filter)
  - [ ] `get_doc_by_id()` - Get document
  - [ ] `update_doc()` - Update and save version
  - [ ] `delete_doc()` - Delete document
- [ ] Create `app/services/doc/version_service.py`
  - [ ] `create_version()` - Save version on update
  - [ ] `get_versions()` - List versions (limit 10)
  - [ ] `restore_version()` - Restore old version

**Files to Create**:
- `app/services/doc/folder_service.py`
- `app/services/doc/doc_service.py`
- `app/services/doc/version_service.py`

---

### 🔲 Task 5.3: Doc Domain - Router Layer
**Status**: PENDING
**Priority**: MEDIUM
**Estimated Time**: 2 hours

**Subtasks**:
- [ ] Create `app/routers/doc/folder_router.py`
  - [ ] GET `/api/projects/{id}/doc-folders` - List folders
  - [ ] POST `/api/projects/{id}/doc-folders` - Create folder
  - [ ] PATCH `/api/doc-folders/{id}` - Update folder
  - [ ] DELETE `/api/doc-folders/{id}` - Delete folder
- [ ] Create `app/routers/doc/doc_router.py`
  - [ ] GET `/api/projects/{id}/docs` - List docs
  - [ ] POST `/api/projects/{id}/docs` - Create doc
  - [ ] GET `/api/docs/{id}` - Get doc
  - [ ] PATCH `/api/docs/{id}` - Update doc
  - [ ] DELETE `/api/docs/{id}` - Delete doc
  - [ ] GET `/api/docs/{id}/versions` - Get versions
  - [ ] POST `/api/docs/{id}/restore/{version}` - Restore version

**Files to Create**:
- `app/routers/doc/folder_router.py`
- `app/routers/doc/doc_router.py`

---

## 📦 Phase 6: File Domain (Week 6)

### 🔲 Task 6.1: File Domain - Models
**Status**: PENDING
**Priority**: MEDIUM
**Estimated Time**: 2 hours

**Subtasks**:
- [ ] Create `app/models/file/entities.py`
  - [ ] FileFolder entity (id, project_id, name, parent_folder_id)
  - [ ] File entity (id, project_id, folder_id, original_name, stored_name, file_type, file_size, uploader_id)
  - [ ] Add relationships
- [ ] Create `app/models/file/schemas.py`
  - [ ] FileFolderCreate schema
  - [ ] FileFolderResponse schema
  - [ ] FileUpload schema
  - [ ] FileResponse schema (include uploader info)

**Files to Create**:
- `app/models/file/entities.py`
- `app/models/file/schemas.py`

---

### 🔲 Task 6.2: File Domain - Service Layer
**Status**: PENDING
**Priority**: MEDIUM
**Estimated Time**: 4 hours

**Subtasks**:
- [ ] Create `app/services/file/folder_service.py`
  - [ ] `create_folder()` - Create file folder
  - [ ] `get_project_folders()` - List folders
  - [ ] `update_folder()` - Rename folder
  - [ ] `delete_folder()` - Delete folder (move files to root)
- [ ] Create `app/services/file/file_service.py`
  - [ ] `upload_file()` - Save file to disk and DB
  - [ ] `get_project_files()` - List files (with folder filter)
  - [ ] `get_file_by_id()` - Get file metadata
  - [ ] `download_file()` - Stream file
  - [ ] `delete_file()` - Delete file from disk and DB
  - [ ] `validate_file_type()` - Check allowed types
  - [ ] `generate_unique_filename()` - UUID + extension
- [ ] Create `app/services/file/storage_service.py`
  - [ ] `save_to_disk()` - Save file to uploads/
  - [ ] `delete_from_disk()` - Remove file
  - [ ] `create_thumbnail()` - Generate image thumbnails

**Files to Create**:
- `app/services/file/folder_service.py`
- `app/services/file/file_service.py`
- `app/services/file/storage_service.py`

---

### 🔲 Task 6.3: File Domain - Router Layer
**Status**: PENDING
**Priority**: MEDIUM
**Estimated Time**: 3 hours

**Subtasks**:
- [ ] Create `app/routers/file/folder_router.py`
  - [ ] GET `/api/projects/{id}/file-folders` - List folders
  - [ ] POST `/api/projects/{id}/file-folders` - Create folder
  - [ ] PATCH `/api/file-folders/{id}` - Update folder
  - [ ] DELETE `/api/file-folders/{id}` - Delete folder
- [ ] Create `app/routers/file/file_router.py`
  - [ ] GET `/api/projects/{id}/files` - List files
  - [ ] POST `/api/projects/{id}/files` - Upload file (multipart)
  - [ ] GET `/api/files/{id}` - Get file metadata
  - [ ] GET `/api/files/{id}/download` - Download file
  - [ ] DELETE `/api/files/{id}` - Delete file

**Files to Create**:
- `app/routers/file/folder_router.py`
- `app/routers/file/file_router.py`

---

## 📦 Phase 7: Chat Domain (Week 7)

### 🔲 Task 7.1: Chat Domain - Models
**Status**: PENDING
**Priority**: LOW
**Estimated Time**: 2 hours

**Subtasks**:
- [ ] Create `app/models/chat/entities.py`
  - [ ] ChatMessage entity (id, project_id, sender_id, content, message_type, file_id, edited)
  - [ ] UserPresence entity (user_id, project_id, status, last_seen)
  - [ ] Add relationships
- [ ] Create `app/models/chat/schemas.py`
  - [ ] MessageCreate schema
  - [ ] MessageResponse schema (include sender info)
  - [ ] PresenceUpdate schema
  - [ ] WebSocketMessage schema (for events)

**Files to Create**:
- `app/models/chat/entities.py`
- `app/models/chat/schemas.py`

---

### 🔲 Task 7.2: Chat Domain - Service Layer
**Status**: PENDING
**Priority**: LOW
**Estimated Time**: 4 hours

**Subtasks**:
- [ ] Create `app/services/chat/message_service.py`
  - [ ] `create_message()` - Save message to DB
  - [ ] `get_project_messages()` - Get message history (last 50)
  - [ ] `delete_message()` - Delete message
  - [ ] `get_older_messages()` - Pagination for infinite scroll
- [ ] Create `app/services/chat/presence_service.py`
  - [ ] `update_presence()` - Update user online status
  - [ ] `get_online_users()` - List online users in project
  - [ ] `mark_away()` - Mark user as away
  - [ ] `mark_offline()` - Mark user offline
- [ ] Create `app/services/chat/websocket_service.py`
  - [ ] `connection_manager` - Manage WebSocket connections
  - [ ] `broadcast_to_project()` - Send message to all in project
  - [ ] `send_to_user()` - Send to specific user
  - [ ] `handle_message()` - Process incoming messages

**Files to Create**:
- `app/services/chat/message_service.py`
- `app/services/chat/presence_service.py`
- `app/services/chat/websocket_service.py`

---

### 🔲 Task 7.3: Chat Domain - Router & WebSocket Layer
**Status**: PENDING
**Priority**: LOW
**Estimated Time**: 4 hours

**Subtasks**:
- [ ] Create `app/routers/chat/message_router.py`
  - [ ] GET `/api/projects/{id}/chat/messages` - Get history
  - [ ] POST `/api/projects/{id}/chat/messages` - Send (fallback)
  - [ ] DELETE `/api/chat/messages/{id}` - Delete message
- [ ] Create `app/routers/chat/websocket_router.py`
  - [ ] WebSocket `/ws/{project_id}` - Real-time connection
  - [ ] Authenticate via query token
  - [ ] Handle connect/disconnect
  - [ ] Handle message sending
  - [ ] Broadcast to project members
  - [ ] Handle typing indicators

**Files to Create**:
- `app/routers/chat/message_router.py`
- `app/routers/chat/websocket_router.py`

---

## 📦 Phase 8: Dashboard & Integration (Week 8)

### 🔲 Task 8.1: Dashboard Service
**Status**: PENDING
**Priority**: LOW
**Estimated Time**: 3 hours

**Subtasks**:
- [ ] Create `app/services/project/dashboard_service.py`
  - [ ] `get_project_stats()` - Count tasks, docs, files, chats
  - [ ] `get_pending_tasks()` - User's incomplete tasks
  - [ ] `get_recent_activity()` - Last 10 activities (placeholder)
  - [ ] Aggregate data from multiple domains

**Files to Create**:
- `app/services/project/dashboard_service.py`

---

### 🔲 Task 8.2: Dashboard Router
**Status**: PENDING
**Priority**: LOW
**Estimated Time**: 1 hour

**Subtasks**:
- [ ] Create `app/routers/project/dashboard_router.py`
  - [ ] GET `/api/projects/{id}/dashboard` - Get dashboard data
  - [ ] Return stats, pending tasks, activity

**Files to Create**:
- `app/routers/project/dashboard_router.py`

---

### 🔲 Task 8.3: Integration Testing
**Status**: PENDING
**Priority**: HIGH
**Estimated Time**: 4 hours

**Subtasks**:
- [ ] Create test database setup
- [ ] Write integration tests for each domain
  - [ ] Test user registration and login
  - [ ] Test project CRUD and membership
  - [ ] Test message board operations
  - [ ] Test todo operations
  - [ ] Test doc operations
  - [ ] Test file upload/download
  - [ ] Test WebSocket chat
- [ ] Test cross-domain operations
  - [ ] Deleting project deletes all related data
  - [ ] User can only access projects they're member of

**Files to Create**:
- `tests/conftest.py`
- `tests/test_auth.py`
- `tests/test_projects.py`
- `tests/test_messages.py`
- `tests/test_todos.py`
- `tests/test_docs.py`
- `tests/test_files.py`
- `tests/test_chat.py`

---

## 📦 Phase 9: Documentation & Polish (Week 9-10)

### 🔲 Task 9.1: API Documentation
**Status**: PENDING
**Priority**: MEDIUM
**Estimated Time**: 2 hours

**Subtasks**:
- [ ] Add detailed docstrings to all endpoints
- [ ] Add request/response examples to schemas
- [ ] Add tags and descriptions to routers
- [ ] Enhance Swagger UI with examples

---

### 🔲 Task 9.2: Error Handling
**Status**: PENDING
**Priority**: HIGH
**Estimated Time**: 3 hours

**Subtasks**:
- [ ] Create custom exception classes
- [ ] Add global exception handler
- [ ] Standardize error responses
- [ ] Add proper logging

---

### 🔲 Task 9.3: Performance Optimization
**Status**: PENDING
**Priority**: MEDIUM
**Estimated Time**: 3 hours

**Subtasks**:
- [ ] Add database indexes
- [ ] Optimize queries (use eager loading)
- [ ] Add caching for frequently accessed data
- [ ] Add rate limiting to endpoints

---

## 📊 Progress Tracking

### Overall Progress: 42% (5/12 major milestones)

| Phase | Tasks | Status | Progress |
|-------|-------|--------|----------|
| **Foundation** | 1/1 | ✅ Complete | 100% |
| **User Domain** | 4/4 | ✅ Complete | 100% |
| **Project Domain** | 0/3 | ⚪ Pending | 0% |
| **Message Domain** | 0/3 | ⚪ Pending | 0% |
| **Todo Domain** | 0/3 | ⚪ Pending | 0% |
| **Doc Domain** | 0/3 | ⚪ Pending | 0% |
| **File Domain** | 0/3 | ⚪ Pending | 0% |
| **Chat Domain** | 0/3 | ⚪ Pending | 0% |
| **Dashboard** | 0/2 | ⚪ Pending | 0% |
| **Testing** | 0/1 | ⚪ Pending | 0% |
| **Documentation** | 0/1 | ⚪ Pending | 0% |
| **Polish** | 0/2 | ⚪ Pending | 0% |

**Phase 1 (Foundation & User Auth)**: ✅ COMPLETED

---

## 🎯 Current Focus

**Next Task**: Task 2.1 - Project Domain Models
**Priority**: HIGH
**Estimated Completion**: 2 hours

**Completed in this session**:
- ✅ User Domain Models (entities + schemas)
- ✅ User Service Layer (business logic)
- ✅ Authentication Service (JWT handling)
- ✅ User Routers (API endpoints)
- ✅ Dependencies (DI system)

---

## 📝 Notes

### Key Decisions
- Using SQLite for MVP (easy to switch to PostgreSQL later)
- Using local file storage (can move to S3 later)
- WebSocket for real-time chat (FastAPI native support)
- JWT for authentication (24-hour expiry)

### Architecture Highlights
- Each domain is completely independent
- Services never import from other domain services
- Routers are thin - business logic in services
- All database operations are async
- Following Repository pattern via SQLAlchemy

---

## ✅ Completion Criteria

### Phase 1 Complete When:
- [x] Backend structure is set up
- [ ] Users can register and login
- [ ] JWT authentication works
- [ ] Protected endpoints require valid token

### Phase 2 Complete When:
- [ ] Users can create projects
- [ ] Users can add/remove members
- [ ] Only members can access project data
- [ ] Deleting project cascades properly

### MVP Complete When:
- [ ] All 8 features are functional
- [ ] Integration tests pass
- [ ] API documentation is complete
- [ ] Error handling is robust
- [ ] Performance is acceptable (<500ms API responses)

---

**Last Updated**: 2025-11-08
**Next Review**: After completing Task 1.2
