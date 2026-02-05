"""
Integration tests for admin user management endpoints.

Run the FastAPI server first, then execute: pytest backend/tests/integration/test_admin_endpoints.py
"""

import requests
import json

BASE_URL = "http://localhost:8000"


def print_response(title: str, response: requests.Response):
    """Pretty print API responses."""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")
    print(f"Status: {response.status_code}")
    try:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except:
        print(f"Response: {response.text}")


def test_admin_workflow():
    """Test complete admin workflow for user management."""
    
    print("\n" + "="*60)
    print("  🔐 ADMIN USER MANAGEMENT TEST SUITE")
    print("="*60)
    
    # ============================================
    # SETUP: Create test users
    # ============================================
    
    print("\n📋 SETUP: Creating Test Users")
    
    # 1. Create admin user (manually created via script)
    admin_credentials = {
        "username": "ali.abouelazz@gmail.com",
        "password": "Pinkfloyd56,"
    }
    
    # 2. Create regular test user
    regular_user_data = {
        "email": "regular1@test.com",
        "username": "regularuser1",
        "password": "RegularPass123!6"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=regular_user_data)
    print_response("Register Regular User", response)
    
    if response.status_code == 201:
        regular_user_id = response.json()["id"]
    else:
        print("⚠️  Regular user might already exist, continuing...")
        regular_user_id = None
    
    # ============================================
    # TEST 1: Admin Login
    # ============================================
    
    print("\n🔹 TEST 1: Admin Login")
    response = requests.post(
        f"{BASE_URL}/auth/login",
        data=admin_credentials
    )
    print_response("Admin Login", response)
    
    if response.status_code != 200:
        print("❌ Admin login failed. Make sure admin user exists!")
        print("   Run: python -m backend.scripts.create_admin")
        return
    
    admin_token = response.json()["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    
    # ============================================
    # TEST 2: List All Users (Admin Only)
    # ============================================
    
    print("\n🔹 TEST 2: List All Users (Admin)")
    response = requests.get(f"{BASE_URL}/users/", headers=admin_headers)
    print_response("List Users", response)
    
    assert response.status_code == 200, "Admin should be able to list users"
    users_data = response.json()
    print(f"✅ Found {users_data['total']} users")
    
    # ============================================
    # TEST 3: Create User as Admin
    # ============================================
    
    print("\n🔹 TEST 3: Create User as Admin")
    new_user_data = {
        "email": "created_by_admin@test.com",
        "username": "adminCreatedUser",
        "password": "Pass123456!",
        "role": "user",
        "is_active": True,
        "is_verified": True  # Admin can pre-verify
    }
    
    response = requests.post(
        f"{BASE_URL}/users/",
        json=new_user_data,
        headers=admin_headers
    )
    print_response("Create User", response)
    
    if response.status_code == 201:
        created_user_id = response.json()["id"]
        print(f"✅ Created user ID: {created_user_id}")
    else:
        print("⚠️  User might already exist")
        created_user_id = None
    
    # ============================================
    # TEST 4: Get User Statistics
    # ============================================
    
    print("\n🔹 TEST 4: Get User Statistics")
    response = requests.get(
        f"{BASE_URL}/users/stats/overview",
        headers=admin_headers
    )
    print_response("User Stats", response)
    assert response.status_code == 200, "Admin should access stats"
    
    # ============================================
    # TEST 5: Update User (Admin)
    # ============================================
    
    if created_user_id:
        print("\n🔹 TEST 5: Update User")
        update_data = {
            "username": "updatedUsername",
            "is_verified": True
        }
        
        response = requests.patch(
            f"{BASE_URL}/users/{created_user_id}",
            json=update_data,
            headers=admin_headers
        )
        print_response("Update User", response)
        assert response.status_code == 200, "Admin should update users"
    
    # ============================================
    # TEST 6: Promote User to Admin
    # ============================================
    
    if created_user_id:
        print("\n🔹 TEST 6: Promote User to Admin")
        response = requests.post(
            f"{BASE_URL}/users/{created_user_id}/promote",
            headers=admin_headers
        )
        print_response("Promote User", response)
        
        if response.status_code == 200:
            print(f"✅ User promoted to admin")
            
            # Verify role change
            response = requests.get(
                f"{BASE_URL}/users/{created_user_id}",
                headers=admin_headers
            )
            user = response.json()
            assert user["role"] == "admin", "User should now be admin"
    
    # ============================================
    # TEST 7: Demote Admin to User
    # ============================================
    
    if created_user_id:
        print("\n🔹 TEST 7: Demote Admin to User")
        response = requests.post(
            f"{BASE_URL}/users/{created_user_id}/demote",
            headers=admin_headers
        )
        print_response("Demote User", response)
        assert response.status_code == 200, "Admin should demote users"
    
    # ============================================
    # TEST 8: Soft Delete User
    # ============================================
    
    if created_user_id:
        print("\n🔹 TEST 8: Soft Delete User")
        response = requests.delete(
            f"{BASE_URL}/users/{created_user_id}",
            headers=admin_headers
        )
        print_response("Soft Delete User", response)
        assert response.status_code == 200, "Admin should soft delete users"
        
        # Verify user is deactivated
        response = requests.get(
            f"{BASE_URL}/users/{created_user_id}",
            headers=admin_headers
        )
        user = response.json()
        assert user["is_active"] == False, "User should be deactivated"
    
    # ============================================
    # TEST 9: Activate User
    # ============================================
    
    if created_user_id:
        print("\n🔹 TEST 9: Activate User")
        response = requests.post(
            f"{BASE_URL}/users/{created_user_id}/activate",
            headers=admin_headers
        )
        print_response("Activate User", response)
        assert response.status_code == 200, "Admin should activate users"
    
    # ============================================
    # TEST 10: Regular User Cannot Access Admin Endpoints
    # ============================================
    
    print("\n🔹 TEST 10: Regular User Authorization Check")
    
    # Login as regular user
    regular_login = {
        "username": "regular@test.com",
        "password": "RegularPass123!"
    }
    response = requests.post(f"{BASE_URL}/auth/login", data=regular_login)
    
    if response.status_code == 200:
        regular_token = response.json()["access_token"]
        regular_headers = {"Authorization": f"Bearer {regular_token}"}
        
        # Try to list users (should fail)
        response = requests.get(f"{BASE_URL}/users/", headers=regular_headers)
        print_response("Regular User Tries List Users", response)
        assert response.status_code == 403, "Regular user should be denied"
        print("✅ Authorization working correctly")
    
    # ============================================
    # TEST 11: Filter Users by Role
    # ============================================
    
    print("\n🔹 TEST 11: Filter Users by Role")
    response = requests.get(
        f"{BASE_URL}/users/?role=admin",
        headers=admin_headers
    )
    print_response("Filter Admins", response)
    assert response.status_code == 200, "Admin should filter users"
    
    # ============================================
    # TEST 12: Pagination
    # ============================================
    
    print("\n🔹 TEST 12: Pagination")
    response = requests.get(
        f"{BASE_URL}/users/?page=1&page_size=5",
        headers=admin_headers
    )
    print_response("Paginated Users", response)
    data = response.json()
    assert len(data["users"]) <= 5, "Should respect page_size"
    print(f"✅ Pagination working (page {data['page']}, showing {len(data['users'])} users)")
    
    # ============================================
    # CLEANUP: Permanent Delete Test User
    # ============================================
    
    if created_user_id:
        print("\n🧹 CLEANUP: Permanent Delete Test User")
        response = requests.delete(
            f"{BASE_URL}/users/{created_user_id}?permanent=true",
            headers=admin_headers
        )
        print_response("Permanent Delete", response)
    
    print("\n" + "="*60)
    print("  ✅ ADMIN USER MANAGEMENT TESTS COMPLETE!")
    print("="*60)


def test_unauthorized_access():
    """Test that endpoints are properly protected."""
    print("\n🔹 Test: Unauthorized Access to Admin Endpoints")
    
    # Try without token
    response = requests.get(f"{BASE_URL}/users/")
    print_response("Access Without Token", response)
    assert response.status_code == 401, "Should require authentication"
    
    print("✅ Endpoint protection working correctly")


if __name__ == "__main__":
    try:
        # Check server connectivity
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code != 200:
            print("❌ Server not responding. Start with: invoke backend")
            exit(1)
        
        print("✅ Server is running\n")
        
        # Run tests
        test_admin_workflow()
        test_unauthorized_access()
        
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Start with: invoke backend")