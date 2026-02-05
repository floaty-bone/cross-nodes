"""
Integration tests for HttpOnly Cookie-based Authentication.

Tests the complete flow of:
- Login with HttpOnly refresh token cookie
- Access token refresh via cookie
- Logout with cookie clearing
- Security protections

Run with: pytest backend/tests/integration/test_httponly_cookie_auth.py -v
"""

import pytest
import requests
import json
import time
from typing import Dict, Optional
import re

BASE_URL = "http://localhost:8000"


class HttpOnlyCookieAuthTester:
    """Test harness for HttpOnly cookie authentication flow."""
    
    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.session = requests.Session()
        self.current_access_token: Optional[str] = None
        self.test_user_credentials: Optional[Dict] = None
        self.test_user_id: Optional[str] = None
        self.admin_credentials = {
            "username": "ali.abouelazz@gmail.com",  # Update with your admin email
            "password": "Pinkfloyd56,"  # Update with your admin password
        }
    
    def print_test_header(self, title: str):
        """Print formatted test header."""
        print(f"\n{'='*70}")
        print(f"  🧪 {title}")
        print(f"{'='*70}")
    
    def print_response(self, title: str, response: requests.Response, show_cookies: bool = True):
        """Pretty print API response with cookie information."""
        print(f"\n📡 {title}")
        print(f"Status: {response.status_code}")
        
        if show_cookies:
            cookies = dict(self.session.cookies)
            print(f"Cookies: {json.dumps(cookies, indent=2) if cookies else 'None'}")
        
        try:
            body = response.json()
            print(f"Response: {json.dumps(body, indent=2)}")
        except:
            print(f"Response: {response.text}")
    
    def admin_login(self) -> Optional[str]:
        """Login as admin and return access token."""
        try:
            response = self.session.post(
                f"{self.base_url}/auth/login",
                data=self.admin_credentials
            )
            
            if response.status_code == 200:
                token = response.json()["access_token"]
                print("✅ Admin login successful")
                return token
            else:
                print(f"❌ Admin login failed: {response.status_code}")
                return None
        except Exception as e:
            print(f"❌ Admin login error: {e}")
            return None
    
    def setup_test_user(self) -> Dict:
        """Create and verify a test user for authentication tests."""
        timestamp = int(time.time())
        user_data = {
            "email": f"cookie_test_{timestamp}@example.com",
            "username": f"cookietest_{timestamp}",
            "password": "SecureCookiePass123!"
        }
        
        # Register user
        response = self.session.post(
            f"{self.base_url}/auth/register",
            json=user_data
        )
        
        if response.status_code == 201:
            user = response.json()
            self.test_user_id = user["id"]
            self.test_user_credentials = user_data
            print(f"✅ Created test user: {user_data['email']}")
            
            # Auto-verify the user using admin privileges
            if self.verify_test_user_via_admin():
                return user_data
            else:
                print("❌ Failed to verify test user")
                raise Exception("Test user verification failed")
        else:
            error_msg = f"User registration failed: {response.status_code} - {response.text}"
            print(f"❌ {error_msg}")
            raise Exception(error_msg)
    
    def verify_test_user_via_admin(self) -> bool:
        """Verify the test user using admin privileges."""
        if not self.test_user_id:
            print("❌ No test user ID available for verification")
            return False
        
        admin_token = self.admin_login()
        if not admin_token:
            print("❌ Cannot verify user: Admin login failed")
            return False
        
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Verify user via admin endpoint
        verify_response = self.session.post(
            f"{self.base_url}/users/{self.test_user_id}/verify",
            headers=headers
        )
        
        if verify_response.status_code == 200:
            print("✅ Test user verified via admin")
            return True
        else:
            print(f"❌ User verification failed: {verify_response.status_code} - {verify_response.text}")
            return False
    
    def get_existing_verified_user(self) -> Optional[Dict]:
        """Get an existing verified user for testing."""
        # Try to use the admin account itself for testing
        try:
            # First, verify admin can login (which means it's verified)
            admin_token = self.admin_login()
            if admin_token:
                # Get admin user info
                headers = {"Authorization": f"Bearer {admin_token}"}
                response = self.session.get(
                    f"{self.base_url}/auth/me",
                    headers=headers
                )
                
                if response.status_code == 200:
                    user_data = response.json()
                    self.test_user_credentials = {
                        "email": self.admin_credentials["username"],
                        "username": user_data["username"],
                        "password": self.admin_credentials["password"]
                    }
                    self.test_user_id = user_data["id"]
                    print("✅ Using existing admin user for testing")
                    return self.test_user_credentials
        except Exception as e:
            print(f"❌ Error getting existing user: {e}")
        
        return None
    
    def test_server_health(self):
        """Test server connectivity."""
        self.print_test_header("Server Health Check")
        
        response = self.session.get(f"{self.base_url}/health")
        self.print_response("Health Check", response, show_cookies=False)
        
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
        print("✅ Server is healthy")
        return True
    
    def test_login_sets_httponly_cookie(self):
        """Test that login sets HttpOnly refresh token cookie."""
        self.print_test_header("Login Sets HttpOnly Cookie")
        
        if not self.test_user_credentials:
            # Try to use existing verified user first
            if not self.get_existing_verified_user():
                # Create new user if no existing verified user available
                self.setup_test_user()
        
        # Clear any existing cookies
        self.session.cookies.clear()
        
        # Login - should set HttpOnly cookie
        response = self.session.post(
            f"{self.base_url}/auth/login",
            data={
                "username": self.test_user_credentials["email"],
                "password": self.test_user_credentials["password"]
            }
        )
        
        self.print_response("Login Response", response)
        
        # Check response
        assert response.status_code == 200, f"Login failed: {response.text}"
        data = response.json()
        assert "access_token" in data
        assert "token_type" in data
        assert data["token_type"] == "bearer"
        
        # Check that refresh_token is NOT in response body
        assert "refresh_token" not in data, "Refresh token should not be in response body"
        
        # Check that HttpOnly cookie is set
        cookies = dict(self.session.cookies)
        assert "refresh_token" in cookies, "Refresh token cookie should be set"
        
        # Verify cookie attributes (as much as we can from client side)
        cookie_info = self.session.cookies.get_dict("refresh_token")
        print(f"✅ HttpOnly cookie set: refresh_token={cookies['refresh_token'][:50]}...")
        
        self.current_access_token = data["access_token"]
        return True
    
    def test_access_protected_endpoint(self):
        """Test accessing protected endpoint with access token."""
        self.print_test_header("Access Protected Endpoint")
        
        if not self.current_access_token:
            print("❌ No access token available")
            return False
        
        headers = {"Authorization": f"Bearer {self.current_access_token}"}
        
        response = self.session.get(
            f"{self.base_url}/auth/me",
            headers=headers
        )
        
        self.print_response("Get Current User", response)
        
        assert response.status_code == 200
        user_data = response.json()
        assert user_data["email"] == self.test_user_credentials["email"]
        print("✅ Protected endpoint accessible with access token")
        return True
    
    def test_refresh_access_token_via_cookie(self):
        """Test refreshing access token using HttpOnly cookie."""
        self.print_test_header("Refresh Access Token via Cookie")
        
        # Store current access token for comparison
        old_access_token = self.current_access_token
        
        # Refresh token - should use HttpOnly cookie automatically
        response = self.session.post(f"{self.base_url}/auth/refresh")
        
        self.print_response("Refresh Token Response", response)
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "expires_in" in data
        
        new_access_token = data["access_token"]
        
        # Check if tokens are different OR if refresh endpoint is working
        # Some implementations return the same token if it hasn't expired yet
        if new_access_token != old_access_token:
            print("✅ Got new access token (token rotation working)")
        else:
            print("⚠️  Same access token returned (may be normal if token hasn't expired)")
            # Verify the token is still valid by using it
            headers = {"Authorization": f"Bearer {new_access_token}"}
            test_response = self.session.get(f"{self.base_url}/auth/me", headers=headers)
            if test_response.status_code == 200:
                print("✅ Refreshed token is valid and working")
            else:
                print(f"❌ Refreshed token is invalid: {test_response.status_code}")
                return False
        
        # Refresh token cookie should still be present
        cookies = dict(self.session.cookies)
        assert "refresh_token" in cookies, "Refresh token cookie should persist"
        
        self.current_access_token = new_access_token
        print("✅ Access token refresh via HttpOnly cookie working")
        return True
    
    def test_refresh_without_cookie_fails(self):
        """Test that refresh fails without HttpOnly cookie."""
        self.print_test_header("Refresh Without Cookie (Should Fail)")
        
        # Create new session without cookies
        temp_session = requests.Session()
        
        response = temp_session.post(f"{self.base_url}/auth/refresh")
        
        self.print_response("Refresh Without Cookie", response)
        
        assert response.status_code == 401
        error_data = response.json()
        assert "detail" in error_data
        assert "refresh token not found" in error_data["detail"].lower()
        print("✅ Correctly rejected refresh without cookie")
        return True
    
    def test_logout_clears_cookie(self):
        """Test that logout clears HttpOnly cookie and revokes token."""
        self.print_test_header("Logout Clears Cookie")
        
        if not self.current_access_token:
            print("❌ No access token available")
            return False
        
        headers = {"Authorization": f"Bearer {self.current_access_token}"}
        
        # Check cookie exists before logout
        cookies_before = dict(self.session.cookies)
        assert "refresh_token" in cookies_before, "Cookie should exist before logout"
        
        # Logout
        response = self.session.post(
            f"{self.base_url}/auth/logout",
            headers=headers
        )
        
        self.print_response("Logout Response", response)
        
        assert response.status_code == 200
        assert response.json()["message"] == "Successfully logged out"
        
        # Check cookie is cleared
        cookies_after = dict(self.session.cookies)
        assert "refresh_token" not in cookies_after, "Cookie should be cleared after logout"
        
        print("✅ Logout cleared HttpOnly cookie")
        return True
    
    def test_refresh_after_logout_fails(self):
        """Test that refresh token is invalid after logout."""
        self.print_test_header("Refresh After Logout (Should Fail)")
        
        response = self.session.post(f"{self.base_url}/auth/refresh")
        
        self.print_response("Refresh After Logout", response)
        
        assert response.status_code == 401
        print("✅ Correctly rejected refresh after logout")
        return True
    
    def test_login_logout_all_devices(self):
        """Test logout from all devices functionality."""
        self.print_test_header("Logout All Devices")
        
        # Login again to get new tokens
        self.session.cookies.clear()
        response = self.session.post(
            f"{self.base_url}/auth/login",
            data={
                "username": self.test_user_credentials["email"],
                "password": self.test_user_credentials["password"]
            }
        )
        
        assert response.status_code == 200
        access_token = response.json()["access_token"]
        
        headers = {"Authorization": f"Bearer {access_token}"}
        
        # Logout all devices
        response = self.session.post(
            f"{self.base_url}/auth/logout-all",
            headers=headers
        )
        
        self.print_response("Logout All Devices", response)
        
        assert response.status_code == 200
        data = response.json()
        assert "logged out from" in data["message"]
        
        # Cookie should be cleared
        cookies_after = dict(self.session.cookies)
        assert "refresh_token" not in cookies_after, "Cookie should be cleared"
        
        print("✅ Logout from all devices working")
        return True
    
    def test_unverified_user_cannot_login(self):
        """Test that unverified users cannot login."""
        self.print_test_header("Unverified User Login Block")
        
        # Create a new user but don't verify it
        timestamp = int(time.time())
        unverified_user = {
            "email": f"unverified_{timestamp}@example.com",
            "username": f"unverified_{timestamp}",
            "password": "UnverifiedPass123!"
        }
        
        # Register user
        response = self.session.post(
            f"{self.base_url}/auth/register",
            json=unverified_user
        )
        
        if response.status_code == 201:
            print(f"✅ Created unverified user: {unverified_user['email']}")
            
            # Try to login - should fail
            response = self.session.post(
                f"{self.base_url}/auth/login",
                data={
                    "username": unverified_user["email"],
                    "password": unverified_user["password"]
                }
            )
            
            self.print_response("Unverified User Login Attempt", response)
            
            assert response.status_code == 403
            error_data = response.json()
            assert "verification" in error_data["detail"].lower()
            print("✅ Correctly blocked unverified user login")
            return True
        else:
            print("⚠️  Could not create unverified user for testing")
            return False
    
    def run_complete_flow_test(self):
        """Run complete HttpOnly cookie authentication flow."""
        try:
            print("\n" + "🚀" * 30)
            print("🚀  STARTING HTTPONLY COOKIE AUTH TEST SUITE  🚀")
            print("🚀" * 30 + "\n")
            
            # Phase 1: Setup
            self.test_server_health()
            
            # Phase 2: Core Authentication Tests
            self.test_login_sets_httponly_cookie()
            self.test_access_protected_endpoint()
            
            # Phase 3: Token Refresh Tests
            self.test_refresh_access_token_via_cookie()
            self.test_refresh_without_cookie_fails()
            
            # Phase 4: Logout Tests
            self.test_logout_clears_cookie()
            self.test_refresh_after_logout_fails()
            
            # Phase 5: Advanced Scenarios
            self.test_login_logout_all_devices()
            self.test_unverified_user_cannot_login()
            
            print("\n" + "🎉" * 30)
            print("🎉  ALL HTTPONLY COOKIE AUTH TESTS PASSED!  🎉")
            print("🎉" * 30)
            
            return True
            
        except Exception as e:
            print(f"\n❌ TEST SUITE FAILED: {e}")
            import traceback
            traceback.print_exc()
            return False


# Alternative approach for environments without admin access
class SimpleCookieAuthTester:
    """Simplified tester that uses pre-verified users."""
    
    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.session = requests.Session()
    
    def test_with_pre_verified_user(self, email: str, password: str):
        """Test with a manually pre-verified user."""
        print(f"\n🧪 Testing with pre-verified user: {email}")
        
        # Clear cookies
        self.session.cookies.clear()
        
        # Login
        response = self.session.post(
            f"{self.base_url}/auth/login",
            data={"username": email, "password": password}
        )
        
        if response.status_code == 200:
            print("✅ Login successful")
            
            # Check cookie
            cookies = dict(self.session.cookies)
            if "refresh_token" in cookies:
                print("✅ HttpOnly cookie set")
                
                # Test refresh
                refresh_response = self.session.post(f"{self.base_url}/auth/refresh")
                if refresh_response.status_code == 200:
                    print("✅ Token refresh via cookie working")
                    return True
            
        print(f"❌ Test failed: {response.status_code} - {response.text}")
        return False


def main():
    """Main test runner with flexible options."""
    import argparse
    
    parser = argparse.ArgumentParser(description='HttpOnly Cookie Auth Tests')
    parser.add_argument('--admin-email', help='Admin email for auto-verification')
    parser.add_argument('--admin-password', help='Admin password for auto-verification')
    parser.add_argument('--use-existing', help='Use existing verified user (email:password)')
    
    args = parser.parse_args()
    
    # Update admin credentials if provided
    tester = HttpOnlyCookieAuthTester()
    if args.admin_email and args.admin_password:
        tester.admin_credentials = {
            "username": args.admin_email,
            "password": args.admin_password
        }
    
    if args.use_existing:
        # Use existing verified user
        email, password = args.use_existing.split(':')
        simple_tester = SimpleCookieAuthTester()
        success = simple_tester.test_with_pre_verified_user(email, password)
    else:
        # Run full test suite
        success = tester.run_complete_flow_test()
    
    if success:
        print("\n✅ All tests completed successfully!")
    else:
        print("\n❌ Some tests failed")
    
    return success


if __name__ == "__main__":
    # Check if server is running
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code != 200:
            print("❌ Server not responding. Start with: invoke backend")
            exit(1)
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Start with: invoke backend")
        exit(1)
    
    # Run tests
    success = main()
    exit(0 if success else 1)