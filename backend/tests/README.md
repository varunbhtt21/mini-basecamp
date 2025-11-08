# Mini Basecamp - API Testing Guide

## Overview

This directory contains comprehensive test scripts for validating all implemented API endpoints and business logic.

## Test Coverage

The test suite covers:

### User Domain (Authentication & User Management)
- ✅ User registration with validation
- ✅ Login with JWT token generation
- ✅ Password validation (strength requirements)
- ✅ Duplicate email prevention
- ✅ Get current user
- ✅ User search by email
- ✅ Authentication guards

### Project Domain (Project & Member Management)
- ✅ Project creation with auto-membership
- ✅ Project listing (user's projects)
- ✅ Project details with member count
- ✅ Project updates (creator-only)
- ✅ Project archival/unarchival
- ✅ Member addition (by email)
- ✅ Member removal
- ✅ Creator protection (cannot remove)
- ✅ Permission checks (member/creator)

### Todo Domain (Task Management)
- ✅ Todo list creation
- ✅ Todo creation with assignees
- ✅ Multiple assignee support
- ✅ Todo completion tracking
- ✅ Todo updates and reassignment
- ✅ Reordering todos
- ✅ Get user's assigned todos
- ✅ Todo counts (total/completed)
- ✅ Position management

## Prerequisites

1. **Install requests library:**
   ```bash
   pip install requests
   # or using uv
   uv add requests
   ```

2. **Start the backend server:**
   ```bash
   # Make sure you're in the backend directory
   cd backend

   # Run the development server
   python run_dev.py

   # Or using uvicorn directly
   uvicorn app.main:app --reload --port 8000
   ```

3. **Ensure database is initialized:**
   - The server should create the SQLite database automatically on first run
   - Database file: `basecamp.db`

## Running Tests

### Run All Tests

```bash
# From backend directory
python tests/test_all_domains.py

# Or make it executable and run directly
chmod +x tests/test_all_domains.py
./tests/test_all_domains.py
```

### Expected Output

```
================================================================================
  MINI BASECAMP - COMPREHENSIVE API TESTS
  Testing User, Project, and Todo Domains
================================================================================

✅ Server Status: healthy

================================================================================
  USER DOMAIN - Registration & Authentication
================================================================================
✅ Register User 1 (Varun)
   → User ID: 1
✅ Register User 2 (Riya)
   → User ID: 2
✅ Register User 3 (John)
   → User ID: 3
✅ Duplicate Email Registration
   → Correctly rejected
...

================================================================================
  TEST SUMMARY
================================================================================

Total Tests: 45+
✅ Passed: 45+
❌ Failed: 0
Pass Rate: 100.0%

🎉 All tests passed! Your API is working correctly.
```

## Test Data Generated

The test script creates the following test data:

**Users:**
- Varun Bhatt (varun@example.com) - Creator
- Riya Sharma (riya@example.com) - Team member
- John Doe (john@example.com) - Team member

**Projects:**
- Website Redesign (created by Varun)
- Mobile App Development (created by Riya)

**Todo Lists:**
- Design Tasks
- Development Tasks

**Todos:**
- Multiple todos with different assignees
- Tasks with due dates
- Completed and incomplete tasks

## Test Categories

### 1. Positive Tests
- Valid data and operations
- Expected success scenarios
- Data retrieval and validation

### 2. Negative Tests
- Invalid credentials
- Unauthorized access attempts
- Duplicate data prevention
- Permission violations
- Missing required fields

### 3. Edge Cases
- Multiple assignees on todos
- Creator protection
- Member-only vs creator-only operations
- Cascade deletions

## Troubleshooting

### Server Not Running
```
❌ Server is not running! Please start the server first.
```
**Solution:** Start the server with `python run_dev.py`

### Connection Refused
```
Error: Connection refused
```
**Solution:** Check if server is running on port 8000

### Test Failures
If tests fail, check:
1. Database is properly initialized
2. No existing test data conflicts
3. All migrations have been run
4. Server logs for detailed error messages

### Reset Test Data

To start fresh:
```bash
# Stop the server
# Delete the database
rm basecamp.db

# Restart the server (will recreate DB)
python run_dev.py

# Run tests again
python tests/test_all_domains.py
```

## Adding New Tests

To add tests for new domains:

1. Add new test functions following the pattern:
   ```python
   def test_new_feature():
       """Test description."""
       response, error = make_request(
           "GET",
           "/new-endpoint",
           token=test_data["tokens"][0],
       )

       if error:
           print_test("Test Name", "FAIL", error)
       else:
           print_test("Test Name", "PASS", "Success message")
   ```

2. Call the test function in `main()`

3. Update this README with new coverage

## CI/CD Integration

This test script can be integrated into CI/CD pipelines:

```yaml
# Example GitHub Actions
- name: Run API Tests
  run: |
    python run_dev.py &
    sleep 5  # Wait for server to start
    python tests/test_all_domains.py
```

## Manual Testing with Swagger

You can also test endpoints manually using the interactive API docs:

1. Start the server
2. Navigate to http://localhost:8000/api/docs
3. Use the "Authorize" button to set your JWT token
4. Test endpoints interactively

## Test Report

After running tests, you'll see:
- Total number of tests executed
- Pass/fail counts
- Pass rate percentage
- Detailed error messages for failures

## Support

If you encounter issues with tests:
1. Check server logs: `tail -f logs/app.log`
2. Verify database state: `sqlite3 basecamp.db`
3. Review test output for specific error messages
