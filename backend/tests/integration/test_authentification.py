"""
Manual testing script for authentication endpoints.

Run the FastAPI server first, then execute this script to test the auth flow.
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

def test_auth_flow():
    """Test complete authentication flow."""
    
    # 1. Register a new user
    print("\n🔹 STEP 1: Register New User")
    register_data = {
        "email": "test@syntra.com",
        "username": "testuser",
        "password": "SecurePass123!"
    }
    response = requests.post(f"{BASE_URL}/auth/register", json=register_data)
    print_response("Register", response)
    
    if response.status_code != 201:
        print("❌ Registration failed. User might already exist.")
        print("   Try with a different email/username or delete the existing user.")
        return
    
    # 2. Login
    print("\n🔹 STEP 2: Login")
    login_data = {
        "username": "test@syntra.com",  # Can use email or username
        "password": "SecurePass123!"
    }
    response = requests.post(
        f"{BASE_URL}/auth/login",
        data=login_data  # OAuth2 uses form data
    )
    print_response("Login", response)
    
    if response.status_code != 200:
        print("❌ Login failed")
        return
    
    tokens = response.json()
    access_token = tokens["access_token"]
    refresh_token = tokens["refresh_token"]
    
    # 3. Get current user profile (protected endpoint)
    print("\n🔹 STEP 3: Get Current User Profile (Protected)")
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
    print_response("Get Profile", response)
    
    # 4. List users (protected endpoint)
    print("\n🔹 STEP 4: List Users (Protected)")
    response = requests.get(f"{BASE_URL}/users/", headers=headers)
    print_response("List Users", response)
    
    # 5. Refresh access token
    print("\n🔹 STEP 5: Refresh Access Token")
    refresh_data = {"refresh_token": refresh_token}
    response = requests.post(f"{BASE_URL}/auth/refresh", json=refresh_data)
    print_response("Refresh Token", response)
    
    if response.status_code == 200:
        new_access_token = response.json()["access_token"]
        print(f"\n✅ New access token: {new_access_token[:50]}...")
    
    # 6. Check active sessions
    print("\n🔹 STEP 6: Check Active Sessions")
    response = requests.get(f"{BASE_URL}/auth/sessions", headers=headers)
    print_response("Active Sessions", response)
    
    # 7. Change password
    print("\n🔹 STEP 7: Change Password")
    password_data = {
        "current_password": "SecurePass123!",
        "new_password": "NewSecurePass456!"
    }
    response = requests.post(
        f"{BASE_URL}/auth/change-password",
        json=password_data,
        headers=headers
    )
    print_response("Change Password", response)
    
    # 8. Try to use old refresh token (should fail after password change)
    print("\n🔹 STEP 8: Try Old Refresh Token (Should Fail)")
    refresh_data = {"refresh_token": refresh_token}
    response = requests.post(f"{BASE_URL}/auth/refresh", json=refresh_data)
    print_response("Refresh with Old Token", response)
    
    # 9. Login with new password
    print("\n🔹 STEP 9: Login with New Password")
    login_data = {
        "username": "test@syntra.com",
        "password": "NewSecurePass456!"
    }
    response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
    print_response("Login with New Password", response)
    
    if response.status_code == 200:
        new_tokens = response.json()
        new_access_token = new_tokens["access_token"]
        new_refresh_token = new_tokens["refresh_token"]
        
        # 10. Logout
        print("\n🔹 STEP 10: Logout")
        headers = {"Authorization": f"Bearer {new_access_token}"}
        logout_data = {"refresh_token": new_refresh_token}
        response = requests.post(
            f"{BASE_URL}/auth/logout",
            json=logout_data,
            headers=headers
        )
        print_response("Logout", response)
    
    print("\n" + "="*60)
    print("  ✅ Authentication Flow Test Complete!")
    print("="*60)

def test_unauthorized_access():
    """Test accessing protected endpoints without authentication."""
    print("\n🔹 Test Unauthorized Access")
    
    response = requests.get(f"{BASE_URL}/users/")
    print_response("Access Protected Endpoint Without Token", response)
    
    if response.status_code == 401:
        print("✅ Correctly rejected unauthorized access")
    else:
        print("❌ Security issue: Protected endpoint accessible without token")

if __name__ == "__main__":
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║        Syntra Authentication System Test Suite            ║
    ║                                                            ║
    ║  Make sure the FastAPI server is running on port 8000     ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    try:
        # Test basic connectivity
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code != 200:
            print("❌ Server not responding. Please start the FastAPI server.")
            exit(1)
        
        print("✅ Server is running\n")
        
        # Run tests
        test_auth_flow()
        test_unauthorized_access()
        
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Please start the FastAPI server with:")
        print("   invoke backend")