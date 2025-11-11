import traceback

from app import app, db
from models.chat import Chat
from models.device import Device
from models.user import User

try:
    with app.app_context():
        # Check database URL
        print(f"Database URL: {app.config['SQLALCHEMY_DATABASE_URI']}")
        
        # Try to create tables
        print("\nCreating tables...")
        db.create_all()
        
        # Check what tables were registered
        print("\nRegistered tables in metadata:")
        for table_name in db.metadata.tables.keys():
            print(f"  - {table_name}")
        
        # Try a simple query to verify connection
        print("\nTesting database connection...")
        result = db.session.execute(db.text("SELECT 1"))
        print("Database connection successful!")
        
        # Check if tables exist in database
        print("\nChecking if tables exist in database...")
        result = db.session.execute(db.text("""
            SELECT tablename FROM pg_tables 
            WHERE schemaname = 'public'
        """))
        tables = result.fetchall()
        print(f"Tables in database: {[t[0] for t in tables]}")
        
except Exception as e:
    print(f"Error: {e}")
    traceback.print_exc()