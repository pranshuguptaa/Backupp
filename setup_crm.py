#!/usr/bin/env python3
"""
Initialize Odoo CRM for OCR System
Creates the necessary database and verifies connection
"""

import odoorpc
import sys
import time

# Configuration
ODOO_HOST = "localhost"
ODOO_PORT = 8069
ODOO_DATABASE = "ocr_crm"
ODOO_ADMIN_PASSWORD = "admin"
ODOO_LANG = "en_US"

def wait_for_odoo(max_attempts=10):
    """Wait for Odoo to be ready"""
    print("Waiting for Odoo to be ready...")
    for i in range(max_attempts):
        try:
            odoo = odoorpc.ODOO(ODOO_HOST, port=ODOO_PORT)
            print("✓ Odoo is accessible")
            return True
        except Exception as e:
            print(f"Attempt {i+1}/{max_attempts}: {e}")
            time.sleep(2)
    return False

def create_database():
    """Create Odoo database for CRM"""
    try:
        print(f"\nCreating database '{ODOO_DATABASE}'...")
        odoo = odoorpc.ODOO(ODOO_HOST, port=ODOO_PORT)
        
        # Create database
        odoo.db.create(ODOO_ADMIN_PASSWORD, ODOO_DATABASE, demo=False, lang=ODOO_LANG, admin_password=ODOO_ADMIN_PASSWORD)
        print(f"✓ Database '{ODOO_DATABASE}' created successfully")
        
        # Wait a bit for database to initialize
        print("Waiting for database initialization...")
        time.sleep(5)
        
        # Test login
        odoo.login(ODOO_DATABASE, 'admin', ODOO_ADMIN_PASSWORD)
        print(f"✓ Successfully logged in as: {odoo.env.user.name}")
        
        return True
        
    except Exception as e:
        if "already exists" in str(e):
            print(f"⚠ Database '{ODOO_DATABASE}' already exists")
            # Try to connect
            try:
                odoo = odoorpc.ODOO(ODOO_HOST, port=ODOO_PORT)
                odoo.login(ODOO_DATABASE, 'admin', ODOO_ADMIN_PASSWORD)
                print(f"✓ Successfully connected to existing database")
                print(f"✓ Logged in as: {odoo.env.user.name}")
                return True
            except Exception as login_error:
                print(f"✗ Failed to login: {login_error}")
                return False
        else:
            print(f"✗ Failed to create database: {e}")
            return False

def update_config():
    """Update config/settings.py with correct database name"""
    import os
    from pathlib import Path
    
    config_path = Path(__file__).parent / "backend" / "config" / "settings.py"
    
    with open(config_path, 'r') as f:
        content = f.read()
    
    # Update database name
    updated = content.replace(
        'os.getenv("ODOO_DB", "postgres")',
        f'os.getenv("ODOO_DB", "{ODOO_DATABASE}")'
    )
    
    with open(config_path, 'w') as f:
        f.write(updated)
    
    print(f"✓ Updated config/settings.py to use database '{ODOO_DATABASE}'")

def main():
    print("="*60)
    print("Odoo CRM Initialization for OCR System")
    print("="*60)
    
    # Step 1: Wait for Odoo
    if not wait_for_odoo():
        print("\n✗ Odoo is not accessible. Make sure Docker containers are running:")
        print("  docker-compose up -d")
        sys.exit(1)
    
    # Step 2: Create database
    if not create_database():
        print("\n✗ Failed to create/connect to database")
        sys.exit(1)
    
    # Step 3: Update config
    update_config()
    
    print("\n" + "="*60)
    print("✓ CRM Initialization Complete!")
    print("="*60)
    print(f"\nOdoo CRM is now ready:")
    print(f"  → Web UI: http://localhost:8069")
    print(f"  → Database: {ODOO_DATABASE}")
    print(f"  → Username: admin")
    print(f"  → Password: {ODOO_ADMIN_PASSWORD}")
    print(f"\nYou can now run: python3 main.py")
    print("The invoice processing will automatically sync to Odoo CRM!")

if __name__ == "__main__":
    main()
