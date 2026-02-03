try:
    import mysql.connector
    print("✅ Library found!")
except ImportError:
    print("❌ Library NOT found. Check your venv!")