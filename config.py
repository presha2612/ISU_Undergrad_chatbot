import os
from dotenv import load_dotenv

# Load environment variables from .env file (ignore if file doesn't exist)
try:
    load_dotenv()
except Exception as e:
    print(f"Warning: Could not load .env file: {e}")
    print("Continuing with default configuration...")

class Config:
    # Flask Configuration
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Active Directory Configuration
    AD_SERVER = os.environ.get('AD_SERVER') or 'ldap://WIDC1.Wesco.local'
    AD_DOMAIN = os.environ.get('AD_DOMAIN') or 'Wesco.local'
    AD_BASE_DN = os.environ.get('AD_BASE_DN') or 'DC=Wesco,DC=local'
    AD_USER_DN = os.environ.get('AD_USER_DN') or 'OU=SBSUsers,OU=Users,OU=MyBusiness,DC=Wesco,DC=local'
    
    # Optional: Specific groups that are allowed to access the application
    AD_ALLOWED_GROUPS = [group.strip() for group in os.environ.get('AD_ALLOWED_GROUPS', '').split(',') if group.strip()] if os.environ.get('AD_ALLOWED_GROUPS') else []
    
    # Session Configuration
    PERMANENT_SESSION_LIFETIME = 3600  # 1 hour in seconds
    
    # Development Mode Configuration
    DEVELOPMENT_MODE = os.environ.get('DEVELOPMENT_MODE', 'true').lower() == 'true' 