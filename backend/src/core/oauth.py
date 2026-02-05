"""
Google OAuth 2.0 integration for sign-in/sign-up.
"""

from authlib.integrations.starlette_client import OAuth
from typing import Optional, Dict, Any
import httpx

from src.config import settings


# Initialize OAuth
oauth = OAuth()

# Register Google OAuth provider
oauth.register(
    name='google',
    client_id=settings.GOOGLE_CLIENT_ID,
    client_secret=settings.GOOGLE_CLIENT_SECRET,
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={
        'scope': 'openid email profile',
        'prompt': 'select_account',  # Always show account selector
    }
)


class GoogleOAuthService:
    """Service for handling Google OAuth operations."""
    
    @staticmethod
    async def get_user_info(access_token: str) -> Optional[Dict[str, Any]]:
        """
        Fetch user information from Google using access token.
        
        Args:
            access_token: Google OAuth access token
            
        Returns:
            User info dict with email, name, picture, etc.
        """
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    'https://www.googleapis.com/oauth2/v2/userinfo',
                    headers={'Authorization': f'Bearer {access_token}'}
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            print(f"Error fetching Google user info: {e}")
            return None
    
    @staticmethod
    def extract_user_data(google_user: Dict[str, Any]) -> Dict[str, str]:
        """
        Extract relevant user data from Google user info.
        
        Args:
            google_user: User info from Google API
            
        Returns:
            Standardized user data dict
        """
        return {
            "email": google_user.get("email"),
            "username": google_user.get("name", "").replace(" ", "_").lower(),
            "google_id": google_user.get("id"),
            "picture": google_user.get("picture"),
            "verified_email": google_user.get("verified_email", False)
        }


google_oauth_service = GoogleOAuthService()