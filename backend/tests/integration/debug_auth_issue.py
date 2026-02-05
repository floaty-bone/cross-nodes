"""
Debug script to identify the authentication issue.
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def debug_admin_login():
    """Debug the admin login process."""
    print("🔍 DEBUGGING ADMIN LOGIN ISSUE")
    print("=" * 50)
    
    admin_credentials = {
        "username": "ali.abouelazz@gmail.com",
        "password": "Pinkfloyd56,"
    }
    
    # Test 1: Basic server connectivity
    print("\n1. Testing server connectivity...")
    try:
        health_response = requests.get(f"{BASE_URL}/health")
        print(f"   Health check: {health_response.status_code}")
        if health_response.status_code == 200:
            print("   ✅ Server is running")
        else:
            print("   ❌ Server health check failed")
    except Exception as e:
        print(f"   ❌ Cannot connect to server: {e}")
        return
    
    # Test 2: Try login with detailed error handling
    print("\n2. Testing admin login...")
    try:
        login_response = requests.post(
            f"{BASE_URL}/auth/login",
            data=admin_credentials,
            timeout=10
        )
        
        print(f"   Login status: {login_response.status_code}")
        print(f"   Response headers: {dict(login_response.headers)}")
        
        if login_response.status_code == 200:
            print("   ✅ Login successful")
            data = login_response.json()
            print(f"   Access token: {data.get('access_token', '')[:50]}...")
            print(f"   Token type: {data.get('token_type')}")
            print(f"   Expires in: {data.get('expires_in')}")
            
            # Check cookies
            cookies = dict(login_response.cookies)
            print(f"   Cookies: {cookies}")
            
        elif login_response.status_code == 401:
            print("   ❌ Unauthorized - invalid credentials")
            print(f"   Response: {login_response.text}")
            
        elif login_response.status_code == 403:
            print("   ❌ Forbidden - user not verified or inactive")
            print(f"   Response: {login_response.text}")
            
        elif login_response.status_code == 500:
            print("   ❌ Internal Server Error")
            print(f"   Response: {login_response.text}")
            
            # Try to get more details from the error
            try:
                error_data = login_response.json()
                print(f"   Error details: {json.dumps(error_data, indent=2)}")
            except:
                print(f"   Raw error: {login_response.text}")
                
        else:
            print(f"   ❌ Unexpected status: {login_response.status_code}")
            print(f"   Response: {login_response.text}")
            
    except requests.exceptions.Timeout:
        print("   ❌ Login request timed out")
    except requests.exceptions.ConnectionError:
        print("   ❌ Connection error during login")
    except Exception as e:
        print(f"   ❌ Unexpected error: {e}")

def test_direct_endpoints():
    """Test authentication endpoints directly."""
    print("\n3. Testing authentication endpoints directly...")
    
    endpoints = [
        "/auth/register",
        "/auth/login", 
        "/auth/refresh",
        "/auth/logout"
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"{BASE_URL}{endpoint}")
            print(f"   {endpoint}: GET -> {response.status_code}")
        except Exception as e:
            print(f"   {endpoint}: ❌ {e}")

def check_admin_user_status():
    """Check if the admin user exists and is active/verified."""
    print("\n4. Checking admin user status...")
    
    # First, let's try to see if we can get any user list (might need auth)
    try:
        users_response = requests.get(f"{BASE_URL}/users/")
        print(f"   Users endpoint: {users_response.status_code}")
        if users_response.status_code == 200:
            print("   ✅ Can access users (unexpected - should require auth)")
        elif users_response.status_code == 401:
            print("   ✅ Users endpoint properly protected")
        else:
            print(f"   Unexpected: {users_response.status_code}")
    except Exception as e:
        print(f"   Users endpoint error: {e}")

if __name__ == "__main__":
    print("🚀 Starting Authentication Debug...")
    debug_admin_login()
    test_direct_endpoints() 
    check_admin_user_status()
    print("\n🎯 Debug complete. Check the logs above for issues.")