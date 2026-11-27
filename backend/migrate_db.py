import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), "od_system.db")

def run_migration():
    print(f"Connecting to database at {db_path}...")
    if not os.path.exists(db_path):
        print(f"Database file does not exist at {db_path}. Please make sure the app has started or seed script is run first.")
        # We can still run, but warn
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 1. Create notifications table if it doesn't exist
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        message TEXT NOT NULL,
        is_read BOOLEAN DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    """)
    print("Notifications table verified/created.")

    # 2. Add columns to od_requests if they don't exist
    # Let's inspect existing columns in od_requests
    cursor.execute("PRAGMA table_info(od_requests)")
    columns = [col[1] for col in cursor.fetchall()]

    new_columns = {
        "od_category": "TEXT",
        "time_option": "TEXT",
        "time_start": "TEXT",
        "time_end": "TEXT",
        "is_team": "BOOLEAN DEFAULT 0",
        "team_members": "TEXT"
    }

    for col_name, col_type in new_columns.items():
        if col_name not in columns:
            print(f"Adding column {col_name} to od_requests...")
            cursor.execute(f"ALTER TABLE od_requests ADD COLUMN {col_name} {col_type}")
        else:
            print(f"Column {col_name} already exists in od_requests.")

    # 3. Update existing users
    # Update student Alice Johnson -> Shyam K
    cursor.execute("UPDATE users SET name = 'Shyam K' WHERE email = 'alice@college.edu'")
    # Update HOD Dr. Meena Iyer -> Dr.G.Sathish Kumar
    cursor.execute("UPDATE users SET name = 'Dr.G.Sathish Kumar' WHERE email = 'meena@college.edu'")

    conn.commit()
    conn.close()
    print("Migration completed successfully!")

if __name__ == "__main__":
    run_migration()
