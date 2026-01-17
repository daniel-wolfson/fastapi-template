#!/usr/bin/env python3
"""Quick script to test if all imports work correctly."""

print("Testing imports...")

try:
    print("1. Testing main.py imports...")
    from main import app
    print("   ✓ main.py imports successful")
    
    print("2. Testing core modules...")
    from app.core.config import settings
    from app.core.logger import logger
    print("   ✓ Core modules imported")
    
    print("3. Testing repository layer...")
    from app.repositories.issue_repository import IssueRepository
    print("   ✓ Repository layer imported")
    
    print("4. Testing service layer...")
    from app.services.issue_service import IssueService
    print("   ✓ Service layer imported")
    
    print("5. Testing schemas...")
    from app.schemas.issue import IssueCreate, IssueUpdate, IssueOut
    print("   ✓ Schemas imported")
    
    print("6. Testing API layer...")
    from app.api.v1.api import api_router
    from app.api.v1.endpoints.issues import router
    print("   ✓ API layer imported")
    
    print("7. Testing middleware...")
    from app.middleware.error_handler import error_handler_middleware
    from app.middleware.rate_limiter import rate_limit_middleware
    from app.middleware.timing import timing_middleware
    print("   ✓ Middleware imported")
    
    print("8. Testing storage and tasks...")
    from app.storage import load_data, save_data
    from app.tasks import send_email_notification
    print("   ✓ Storage and tasks imported")
    
    print("\n✅ All imports successful! The refactoring is working correctly.")
    print(f"\nApp info:")
    print(f"  - Title: {app.title}")
    print(f"  - Version: {app.version}")
    print(f"  - Settings: {settings.app_name}")
    
except Exception as e:
    print(f"\n❌ Import failed: {e}")
    import traceback
    traceback.print_exc()
    exit(1)
