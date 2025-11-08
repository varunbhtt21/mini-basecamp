export interface User {
  id: number;
  email: string;
  full_name: string;
  avatar_url: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Project {
  id: number;
  name: string;
  description: string | null;
  color: string;
  status: "ACTIVE" | "ARCHIVED";
  creator_id: number;
  member_count: number;
  created_at: string;
  updated_at: string;
}

export interface ProjectMember {
  user: User;
  added_at: string;
}

export interface TodoList {
  id: number;
  name: string;
  description: string | null;
  project_id: number;
  created_by: number;
  todos?: Todo[];
  created_at: string;
  updated_at: string;
}

export interface Todo {
  id: number;
  title: string;
  description: string | null;
  is_completed: boolean;
  due_date: string | null;
  completed_at: string | null;
  position: number;
  todo_list_id: number;
  created_by: number;
  assignees: User[];
  created_at: string;
  updated_at: string;
}

export interface CreateProjectData {
  name: string;
  description?: string;
  color: string;
}

export interface CreateTodoListData {
  name: string;
  description?: string;
  project_id: number;
}

export interface CreateTodoData {
  title: string;
  description?: string;
  due_date?: string;
  assignee_ids?: number[];
}
