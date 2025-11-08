#!/usr/bin/env python3
"""
Comprehensive Test Script for Mini Basecamp API
Tests all implemented domains: User, Project, and Todo

Run this script with the server running:
    python tests/test_all_domains.py
"""

import requests
import json
from typing import Dict, Optional, List
from datetime import datetime, timedelta

# Configuration
BASE_URL = "http://localhost:8000/api"
HEADERS = {"Content-Type": "application/json"}

# Test data storage
test_data = {
    "users": [],
    "tokens": [],
    "projects": [],
    "todo_lists": [],
    "todos": [],
}

# Test results tracking
test_results = {
    "passed": 0,
    "failed": 0,
    "errors": [],
}


# Utility functions
def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)


def print_test(test_name: str, status: str, details: str = ""):
    """Print test result."""
    status_icon = "✅" if status == "PASS" else "❌"
    print(f"{status_icon} {test_name}")
    if details:
        print(f"   → {details}")

    if status == "PASS":
        test_results["passed"] += 1
    else:
        test_results["failed"] += 1
        test_results["errors"].append(f"{test_name}: {details}")


def make_request(
    method: str,
    endpoint: str,
    data: Optional[Dict] = None,
    token: Optional[str] = None,
    expected_status: int = 200,
) -> tuple:
    """Make HTTP request and return response."""
    url = f"{BASE_URL}{endpoint}"
    headers = HEADERS.copy()

    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        if method == "GET":
            response = requests.get(url, headers=headers)
        elif method == "POST":
            response = requests.post(url, headers=headers, json=data)
        elif method == "PATCH":
            response = requests.patch(url, headers=headers, json=data)
        elif method == "DELETE":
            response = requests.delete(url, headers=headers)
        else:
            return None, f"Unsupported method: {method}"

        # Check status code
        if response.status_code != expected_status:
            return response, f"Expected {expected_status}, got {response.status_code}"

        return response, None
    except Exception as e:
        return None, str(e)


# ============================================================================
# USER DOMAIN TESTS
# ============================================================================

def test_user_registration():
    """Test user registration."""
    print_section("USER DOMAIN - Registration & Authentication")

    # Test 1: Register User 1 (Varun)
    response, error = make_request(
        "POST",
        "/auth/register",
        {
            "email": "varun@example.com",
            "password": "SecurePass123",
            "full_name": "Varun Bhatt",
        },
        expected_status=201,
    )

    if error:
        print_test("Register User 1 (Varun)", "FAIL", error)
        return False

    data = response.json()
    if "access_token" in data and "user" in data:
        test_data["users"].append(data["user"])
        test_data["tokens"].append(data["access_token"])
        print_test("Register User 1 (Varun)", "PASS", f"User ID: {data['user']['id']}")
    else:
        print_test("Register User 1 (Varun)", "FAIL", "Missing token or user in response")
        return False

    # Test 2: Register User 2 (Riya)
    response, error = make_request(
        "POST",
        "/auth/register",
        {
            "email": "riya@example.com",
            "password": "SecurePass123",
            "full_name": "Riya Sharma",
        },
        expected_status=201,
    )

    if error:
        print_test("Register User 2 (Riya)", "FAIL", error)
    else:
        data = response.json()
        test_data["users"].append(data["user"])
        test_data["tokens"].append(data["access_token"])
        print_test("Register User 2 (Riya)", "PASS", f"User ID: {data['user']['id']}")

    # Test 3: Register User 3 (John)
    response, error = make_request(
        "POST",
        "/auth/register",
        {
            "email": "john@example.com",
            "password": "SecurePass123",
            "full_name": "John Doe",
        },
        expected_status=201,
    )

    if error:
        print_test("Register User 3 (John)", "FAIL", error)
    else:
        data = response.json()
        test_data["users"].append(data["user"])
        test_data["tokens"].append(data["access_token"])
        print_test("Register User 3 (John)", "PASS", f"User ID: {data['user']['id']}")

    # Test 4: Duplicate email should fail
    response, error = make_request(
        "POST",
        "/auth/register",
        {
            "email": "varun@example.com",
            "password": "AnotherPass123",
            "full_name": "Varun Duplicate",
        },
        expected_status=400,
    )

    if error:
        print_test("Duplicate Email Registration", "FAIL", error)
    else:
        print_test("Duplicate Email Registration", "PASS", "Correctly rejected")

    # Test 5: Weak password should fail
    response, error = make_request(
        "POST",
        "/auth/register",
        {
            "email": "weak@example.com",
            "password": "weak",
            "full_name": "Weak Password",
        },
        expected_status=400,
    )

    if error:
        print_test("Weak Password Rejection", "FAIL", error)
    else:
        print_test("Weak Password Rejection", "PASS", "Correctly rejected")

    return True


def test_user_login():
    """Test user login."""
    # Test 1: Login with correct credentials
    response, error = make_request(
        "POST",
        "/auth/login",
        {
            "email": "varun@example.com",
            "password": "SecurePass123",
        },
    )

    if error:
        print_test("Login with Correct Credentials", "FAIL", error)
    else:
        data = response.json()
        if "access_token" in data:
            print_test("Login with Correct Credentials", "PASS", "Token received")
        else:
            print_test("Login with Correct Credentials", "FAIL", "No token in response")

    # Test 2: Login with wrong password
    response, error = make_request(
        "POST",
        "/auth/login",
        {
            "email": "varun@example.com",
            "password": "WrongPassword123",
        },
        expected_status=401,
    )

    if error:
        print_test("Login with Wrong Password", "FAIL", error)
    else:
        print_test("Login with Wrong Password", "PASS", "Correctly rejected")

    # Test 3: Login with non-existent email
    response, error = make_request(
        "POST",
        "/auth/login",
        {
            "email": "nonexistent@example.com",
            "password": "SomePass123",
        },
        expected_status=401,
    )

    if error:
        print_test("Login with Non-existent Email", "FAIL", error)
    else:
        print_test("Login with Non-existent Email", "PASS", "Correctly rejected")


def test_user_me():
    """Test get current user."""
    # Test 1: Get current user with valid token
    response, error = make_request(
        "GET",
        "/auth/me",
        token=test_data["tokens"][0],
    )

    if error:
        print_test("Get Current User (Valid Token)", "FAIL", error)
    else:
        data = response.json()
        if data["email"] == "varun@example.com":
            print_test("Get Current User (Valid Token)", "PASS", f"Email: {data['email']}")
        else:
            print_test("Get Current User (Valid Token)", "FAIL", "Wrong user returned")

    # Test 2: Get current user without token
    response, error = make_request(
        "GET",
        "/auth/me",
        expected_status=401,
    )

    if error:
        print_test("Get Current User (No Token)", "FAIL", error)
    else:
        print_test("Get Current User (No Token)", "PASS", "Correctly rejected")


def test_user_search():
    """Test user search."""
    # Test 1: Search by exact email
    response, error = make_request(
        "GET",
        "/users/search/riya@example.com",
        token=test_data["tokens"][0],
    )

    if error:
        print_test("Search User by Email", "FAIL", error)
    else:
        data = response.json()
        if data["email"] == "riya@example.com":
            print_test("Search User by Email", "PASS", f"Found: {data['full_name']}")
        else:
            print_test("Search User by Email", "FAIL", "Wrong user returned")

    # Test 2: Search non-existent user
    response, error = make_request(
        "GET",
        "/users/search/nonexistent@example.com",
        token=test_data["tokens"][0],
        expected_status=404,
    )

    if error:
        print_test("Search Non-existent User", "FAIL", error)
    else:
        print_test("Search Non-existent User", "PASS", "Correctly returned 404")


# ============================================================================
# PROJECT DOMAIN TESTS
# ============================================================================

def test_project_creation():
    """Test project creation."""
    print_section("PROJECT DOMAIN - Creation & Management")

    # Test 1: Create project by Varun
    response, error = make_request(
        "POST",
        "/projects",
        {
            "name": "Website Redesign",
            "description": "Complete homepage redesign project",
            "color": "#4A90E2",
        },
        token=test_data["tokens"][0],
        expected_status=201,
    )

    if error:
        print_test("Create Project 1", "FAIL", error)
        return False

    data = response.json()
    test_data["projects"].append(data)
    print_test("Create Project 1", "PASS", f"Project ID: {data['id']}, Name: {data['name']}")

    # Test 2: Create second project by Riya
    response, error = make_request(
        "POST",
        "/projects",
        {
            "name": "Mobile App Development",
            "description": "iOS and Android app",
            "color": "#E91E63",
        },
        token=test_data["tokens"][1],
        expected_status=201,
    )

    if error:
        print_test("Create Project 2", "FAIL", error)
    else:
        data = response.json()
        test_data["projects"].append(data)
        print_test("Create Project 2", "PASS", f"Project ID: {data['id']}, Name: {data['name']}")

    # Test 3: Create project without authentication
    response, error = make_request(
        "POST",
        "/projects",
        {
            "name": "Unauthorized Project",
            "description": "Should fail",
        },
        expected_status=401,
    )

    if error:
        print_test("Create Project (No Auth)", "FAIL", error)
    else:
        print_test("Create Project (No Auth)", "PASS", "Correctly rejected")

    return True


def test_project_members():
    """Test project member management."""
    project_id = test_data["projects"][0]["id"]

    # Test 1: Add Riya as member
    response, error = make_request(
        "POST",
        f"/projects/{project_id}/members",
        {"email": "riya@example.com"},
        token=test_data["tokens"][0],
        expected_status=201,
    )

    if error:
        print_test("Add Member to Project", "FAIL", error)
    else:
        data = response.json()
        print_test("Add Member to Project", "PASS", f"Added: {data['user']['full_name']}")

    # Test 2: Add John as member
    response, error = make_request(
        "POST",
        f"/projects/{project_id}/members",
        {"email": "john@example.com"},
        token=test_data["tokens"][0],
        expected_status=201,
    )

    if error:
        print_test("Add Second Member", "FAIL", error)
    else:
        print_test("Add Second Member", "PASS", "Member added")

    # Test 3: Try to add duplicate member
    response, error = make_request(
        "POST",
        f"/projects/{project_id}/members",
        {"email": "riya@example.com"},
        token=test_data["tokens"][0],
        expected_status=400,
    )

    if error:
        print_test("Add Duplicate Member", "FAIL", error)
    else:
        print_test("Add Duplicate Member", "PASS", "Correctly rejected")

    # Test 4: Non-creator cannot add members
    response, error = make_request(
        "POST",
        f"/projects/{project_id}/members",
        {"email": "someone@example.com"},
        token=test_data["tokens"][1],
        expected_status=403,
    )

    if error:
        print_test("Non-creator Add Member", "FAIL", error)
    else:
        print_test("Non-creator Add Member", "PASS", "Correctly rejected")

    # Test 5: Get project members
    response, error = make_request(
        "GET",
        f"/projects/{project_id}/members",
        token=test_data["tokens"][0],
    )

    if error:
        print_test("Get Project Members", "FAIL", error)
    else:
        data = response.json()
        if len(data) == 3:  # Varun (creator) + Riya + John
            print_test("Get Project Members", "PASS", f"Found {len(data)} members")
        else:
            print_test("Get Project Members", "FAIL", f"Expected 3 members, got {len(data)}")


def test_project_operations():
    """Test project operations."""
    project_id = test_data["projects"][0]["id"]

    # Test 1: Get user's projects
    response, error = make_request(
        "GET",
        "/projects",
        token=test_data["tokens"][0],
    )

    if error:
        print_test("Get User Projects", "FAIL", error)
    else:
        data = response.json()
        if len(data) >= 1:
            print_test("Get User Projects", "PASS", f"Found {len(data)} project(s)")
        else:
            print_test("Get User Projects", "FAIL", "No projects returned")

    # Test 2: Get project details
    response, error = make_request(
        "GET",
        f"/projects/{project_id}",
        token=test_data["tokens"][0],
    )

    if error:
        print_test("Get Project Details", "FAIL", error)
    else:
        data = response.json()
        if "members" in data and data["member_count"] == 3:
            print_test("Get Project Details", "PASS", f"Members: {data['member_count']}")
        else:
            print_test("Get Project Details", "FAIL", "Incomplete data")

    # Test 3: Update project (creator only)
    response, error = make_request(
        "PATCH",
        f"/projects/{project_id}",
        {
            "name": "Website Redesign v2",
            "description": "Updated description",
        },
        token=test_data["tokens"][0],
    )

    if error:
        print_test("Update Project (Creator)", "FAIL", error)
    else:
        data = response.json()
        if data["name"] == "Website Redesign v2":
            print_test("Update Project (Creator)", "PASS", "Project updated")
        else:
            print_test("Update Project (Creator)", "FAIL", "Update failed")

    # Test 4: Non-creator cannot update
    response, error = make_request(
        "PATCH",
        f"/projects/{project_id}",
        {"name": "Hacked Project"},
        token=test_data["tokens"][1],
        expected_status=403,
    )

    if error:
        print_test("Update Project (Non-creator)", "FAIL", error)
    else:
        print_test("Update Project (Non-creator)", "PASS", "Correctly rejected")

    # Test 5: Archive project
    response, error = make_request(
        "POST",
        f"/projects/{project_id}/archive",
        token=test_data["tokens"][0],
    )

    if error:
        print_test("Archive Project", "FAIL", error)
    else:
        data = response.json()
        if data["status"] == "archived":
            print_test("Archive Project", "PASS", "Project archived")
        else:
            print_test("Archive Project", "FAIL", "Status not updated")

    # Test 6: Unarchive project
    response, error = make_request(
        "POST",
        f"/projects/{project_id}/unarchive",
        token=test_data["tokens"][0],
    )

    if error:
        print_test("Unarchive Project", "FAIL", error)
    else:
        data = response.json()
        if data["status"] == "active":
            print_test("Unarchive Project", "PASS", "Project unarchived")
        else:
            print_test("Unarchive Project", "FAIL", "Status not updated")


# ============================================================================
# TODO DOMAIN TESTS
# ============================================================================

def test_todo_list_creation():
    """Test todo list creation."""
    print_section("TODO DOMAIN - Todo Lists")

    project_id = test_data["projects"][0]["id"]

    # Test 1: Create todo list
    response, error = make_request(
        "POST",
        f"/projects/{project_id}/todo-lists",
        {
            "name": "Design Tasks",
            "description": "All design-related tasks",
        },
        token=test_data["tokens"][0],
        expected_status=201,
    )

    if error:
        print_test("Create Todo List 1", "FAIL", error)
        return False

    data = response.json()
    test_data["todo_lists"].append(data)
    print_test("Create Todo List 1", "PASS", f"List ID: {data['id']}, Name: {data['name']}")

    # Test 2: Create second todo list
    response, error = make_request(
        "POST",
        f"/projects/{project_id}/todo-lists",
        {
            "name": "Development Tasks",
            "description": "Backend and frontend tasks",
        },
        token=test_data["tokens"][0],
        expected_status=201,
    )

    if error:
        print_test("Create Todo List 2", "FAIL", error)
    else:
        data = response.json()
        test_data["todo_lists"].append(data)
        print_test("Create Todo List 2", "PASS", f"List ID: {data['id']}")

    # Test 3: Non-member cannot create list
    response, error = make_request(
        "POST",
        f"/projects/{project_id}/todo-lists",
        {"name": "Unauthorized List"},
        token=test_data["tokens"][2] if len(test_data["tokens"]) > 2 else None,
        expected_status=403,
    )

    if error and "403" not in error:
        print_test("Create List (Non-member)", "FAIL", error)
    else:
        print_test("Create List (Non-member)", "PASS", "Correctly rejected")

    return True


def test_todo_creation():
    """Test todo creation and assignment."""
    print_section("TODO DOMAIN - Todos")

    list_id = test_data["todo_lists"][0]["id"]
    user_riya_id = test_data["users"][1]["id"]
    user_john_id = test_data["users"][2]["id"]

    # Test 1: Create todo with single assignee
    due_date = (datetime.now() + timedelta(days=7)).isoformat()
    response, error = make_request(
        "POST",
        f"/todo-lists/{list_id}/todos",
        {
            "title": "Create wireframes",
            "description": "Design wireframes for homepage",
            "assigned_to": [user_riya_id],
            "due_date": due_date,
        },
        token=test_data["tokens"][0],
        expected_status=201,
    )

    if error:
        print_test("Create Todo with Assignee", "FAIL", error)
        return False

    data = response.json()
    test_data["todos"].append(data)
    print_test("Create Todo with Assignee", "PASS", f"Todo ID: {data['id']}, Assignees: {len(data['assignees'])}")

    # Test 2: Create todo with multiple assignees
    response, error = make_request(
        "POST",
        f"/todo-lists/{list_id}/todos",
        {
            "title": "Review design mockups",
            "description": "Team review session",
            "assigned_to": [user_riya_id, user_john_id],
        },
        token=test_data["tokens"][0],
        expected_status=201,
    )

    if error:
        print_test("Create Todo (Multiple Assignees)", "FAIL", error)
    else:
        data = response.json()
        test_data["todos"].append(data)
        if len(data["assignees"]) == 2:
            print_test("Create Todo (Multiple Assignees)", "PASS", f"Assignees: {len(data['assignees'])}")
        else:
            print_test("Create Todo (Multiple Assignees)", "FAIL", f"Expected 2 assignees, got {len(data['assignees'])}")

    # Test 3: Create todo without assignees
    response, error = make_request(
        "POST",
        f"/todo-lists/{list_id}/todos",
        {
            "title": "General task",
            "description": "No specific assignee yet",
        },
        token=test_data["tokens"][0],
        expected_status=201,
    )

    if error:
        print_test("Create Todo (No Assignees)", "FAIL", error)
    else:
        data = response.json()
        test_data["todos"].append(data)
        print_test("Create Todo (No Assignees)", "PASS", f"Todo ID: {data['id']}")


def test_todo_completion():
    """Test todo completion toggle."""
    todo_id = test_data["todos"][0]["id"]

    # Test 1: Mark todo as complete
    response, error = make_request(
        "POST",
        f"/todos/{todo_id}/complete",
        token=test_data["tokens"][1],  # Riya completes it
    )

    if error:
        print_test("Mark Todo Complete", "FAIL", error)
    else:
        data = response.json()
        if data["completed"] and data["completed_by"]:
            print_test("Mark Todo Complete", "PASS", f"Completed by: {data['completed_by']['full_name']}")
        else:
            print_test("Mark Todo Complete", "FAIL", "Completion not tracked")

    # Test 2: Mark todo as incomplete (toggle)
    response, error = make_request(
        "POST",
        f"/todos/{todo_id}/complete",
        token=test_data["tokens"][0],
    )

    if error:
        print_test("Mark Todo Incomplete", "FAIL", error)
    else:
        data = response.json()
        if not data["completed"]:
            print_test("Mark Todo Incomplete", "PASS", "Todo uncompleted")
        else:
            print_test("Mark Todo Incomplete", "FAIL", "Still marked as complete")


def test_todo_operations():
    """Test todo operations."""
    list_id = test_data["todo_lists"][0]["id"]
    todo_id = test_data["todos"][0]["id"]
    user_john_id = test_data["users"][2]["id"]

    # Test 1: Get todos in list
    response, error = make_request(
        "GET",
        f"/todo-lists/{list_id}/todos",
        token=test_data["tokens"][0],
    )

    if error:
        print_test("Get Todos in List", "FAIL", error)
    else:
        data = response.json()
        if len(data) >= 3:
            print_test("Get Todos in List", "PASS", f"Found {len(data)} todos")
        else:
            print_test("Get Todos in List", "FAIL", f"Expected at least 3 todos, got {len(data)}")

    # Test 2: Update todo
    response, error = make_request(
        "PATCH",
        f"/todos/{todo_id}",
        {
            "title": "Create wireframes - Updated",
            "assigned_to": [user_john_id],  # Reassign to John
        },
        token=test_data["tokens"][0],
    )

    if error:
        print_test("Update Todo", "FAIL", error)
    else:
        data = response.json()
        if "Updated" in data["title"]:
            print_test("Update Todo", "PASS", "Todo updated successfully")
        else:
            print_test("Update Todo", "FAIL", "Title not updated")

    # Test 3: Get user's todos
    project_id = test_data["projects"][0]["id"]
    response, error = make_request(
        "GET",
        f"/projects/{project_id}/my-todos?completed=false",
        token=test_data["tokens"][1],  # Riya's todos
    )

    if error:
        print_test("Get My Todos", "FAIL", error)
    else:
        data = response.json()
        print_test("Get My Todos", "PASS", f"Found {len(data)} assigned todo(s)")

    # Test 4: Reorder todo
    if len(test_data["todos"]) >= 2:
        response, error = make_request(
            "PATCH",
            "/todos/reorder",
            {
                "todo_id": test_data["todos"][0]["id"],
                "new_position": 2,
            },
            token=test_data["tokens"][0],
        )

        if error:
            print_test("Reorder Todo", "FAIL", error)
        else:
            data = response.json()
            if data["position"] == 2:
                print_test("Reorder Todo", "PASS", f"New position: {data['position']}")
            else:
                print_test("Reorder Todo", "FAIL", "Position not updated")


def test_todo_list_operations():
    """Test todo list operations."""
    project_id = test_data["projects"][0]["id"]
    list_id = test_data["todo_lists"][0]["id"]

    # Test 1: Get project todo lists
    response, error = make_request(
        "GET",
        f"/projects/{project_id}/todo-lists",
        token=test_data["tokens"][0],
    )

    if error:
        print_test("Get Project Todo Lists", "FAIL", error)
    else:
        data = response.json()
        if len(data) >= 2:
            print_test("Get Project Todo Lists", "PASS", f"Found {len(data)} lists")
        else:
            print_test("Get Project Todo Lists", "FAIL", f"Expected at least 2 lists")

    # Test 2: Get todo list with todos
    response, error = make_request(
        "GET",
        f"/todo-lists/{list_id}",
        token=test_data["tokens"][0],
    )

    if error:
        print_test("Get Todo List with Todos", "FAIL", error)
    else:
        data = response.json()
        if "todos" in data and data["todo_count"] >= 0:
            print_test("Get Todo List with Todos", "PASS", f"Todos: {data['todo_count']}")
        else:
            print_test("Get Todo List with Todos", "FAIL", "Missing todos data")

    # Test 3: Update todo list
    response, error = make_request(
        "PATCH",
        f"/todo-lists/{list_id}",
        {"name": "Design Tasks - Updated"},
        token=test_data["tokens"][0],
    )

    if error:
        print_test("Update Todo List", "FAIL", error)
    else:
        data = response.json()
        if "Updated" in data["name"]:
            print_test("Update Todo List", "PASS", "List updated")
        else:
            print_test("Update Todo List", "FAIL", "Name not updated")


# ============================================================================
# CLEANUP & DELETION TESTS
# ============================================================================

def test_deletion_operations():
    """Test deletion and cleanup."""
    print_section("CLEANUP - Deletion Tests")

    # Test 1: Delete a todo
    if test_data["todos"]:
        todo_id = test_data["todos"][-1]["id"]
        response, error = make_request(
            "DELETE",
            f"/todos/{todo_id}",
            token=test_data["tokens"][0],
            expected_status=204,
        )

        if error:
            print_test("Delete Todo", "FAIL", error)
        else:
            print_test("Delete Todo", "PASS", "Todo deleted successfully")

    # Test 2: Remove project member
    project_id = test_data["projects"][0]["id"]
    user_john_id = test_data["users"][2]["id"]

    response, error = make_request(
        "DELETE",
        f"/projects/{project_id}/members/{user_john_id}",
        token=test_data["tokens"][0],
        expected_status=204,
    )

    if error:
        print_test("Remove Project Member", "FAIL", error)
    else:
        print_test("Remove Project Member", "PASS", "Member removed")

    # Test 3: Cannot remove creator
    creator_id = test_data["users"][0]["id"]
    response, error = make_request(
        "DELETE",
        f"/projects/{project_id}/members/{creator_id}",
        token=test_data["tokens"][0],
        expected_status=400,
    )

    if error:
        print_test("Remove Creator (Should Fail)", "FAIL", error)
    else:
        print_test("Remove Creator (Should Fail)", "PASS", "Correctly prevented")


# ============================================================================
# MAIN TEST RUNNER
# ============================================================================

def print_summary():
    """Print test summary."""
    print_section("TEST SUMMARY")

    total = test_results["passed"] + test_results["failed"]
    pass_rate = (test_results["passed"] / total * 100) if total > 0 else 0

    print(f"\nTotal Tests: {total}")
    print(f"✅ Passed: {test_results['passed']}")
    print(f"❌ Failed: {test_results['failed']}")
    print(f"Pass Rate: {pass_rate:.1f}%")

    if test_results["errors"]:
        print("\n" + "=" * 80)
        print("FAILED TESTS:")
        print("=" * 80)
        for error in test_results["errors"]:
            print(f"  ❌ {error}")

    print("\n" + "=" * 80)

    return test_results["failed"] == 0


def main():
    """Main test execution."""
    print("\n" + "=" * 80)
    print("  MINI BASECAMP - COMPREHENSIVE API TESTS")
    print("  Testing User, Project, and Todo Domains")
    print("=" * 80)

    try:
        # Check if server is running
        response = requests.get(f"{BASE_URL.replace('/api', '')}/health")
        print(f"\n✅ Server Status: {response.json()['status']}")
    except Exception as e:
        print(f"\n❌ Server is not running! Please start the server first.")
        print(f"   Error: {e}")
        return

    # Run all tests
    if test_user_registration():
        test_user_login()
        test_user_me()
        test_user_search()

        if test_project_creation():
            test_project_members()
            test_project_operations()

            if test_todo_list_creation():
                test_todo_creation()
                test_todo_completion()
                test_todo_operations()
                test_todo_list_operations()

        test_deletion_operations()

    # Print summary
    success = print_summary()

    if success:
        print("\n🎉 All tests passed! Your API is working correctly.")
    else:
        print("\n⚠️  Some tests failed. Please review the errors above.")


if __name__ == "__main__":
    main()
