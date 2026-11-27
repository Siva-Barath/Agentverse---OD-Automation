"""Seed the database with demo users and students."""
from db.database import SessionLocal, engine
from db import models
from core.security import hash_password
from datetime import datetime


def seed():
    models.Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    if db.query(models.User).count() > 0:
        print("Database already seeded.")
        db.close()
        return

    users_data = [
        {"name": "Shyam K", "email": "alice@college.edu", "role": "student", "phone": "+919876543210", "department": "CSE"},
        {"name": "Bob Smith", "email": "bob@college.edu", "role": "student", "phone": "+919876543211", "department": "CSE"},
        {"name": "Dr. Priya Sharma", "email": "priya@college.edu", "role": "class_advisor", "phone": "+919876543212", "department": "CSE"},
        {"name": "Prof. Rajan Kumar", "email": "rajan@college.edu", "role": "coordinator", "phone": "+919876543213", "department": "CSE"},
        {"name": "Dr.G.Sathish Kumar", "email": "meena@college.edu", "role": "hod", "phone": "+919876543214", "department": "CSE"},
        {"name": "Admin User", "email": "admin@college.edu", "role": "admin", "phone": "+919876543215", "department": "Admin"},
    ]

    created_users = []
    for u in users_data:
        user = models.User(
            name=u["name"],
            email=u["email"],
            hashed_password=hash_password("password123"),
            role=u["role"],
            phone=u["phone"],
            department=u["department"],
        )
        db.add(user)
        db.flush()
        created_users.append(user)

    # Create student profiles
    students_data = [
        {"user": created_users[0], "roll": "CS21001", "section": "A", "semester": 6, "attendance": 82.5, "od_count": 1},
        {"user": created_users[1], "roll": "CS21002", "section": "A", "semester": 6, "attendance": 91.0, "od_count": 0},
    ]
    for s in students_data:
        student = models.Student(
            user_id=s["user"].id,
            roll_number=s["roll"],
            section=s["section"],
            semester=s["semester"],
            attendance_percentage=s["attendance"],
            od_count_this_semester=s["od_count"],
        )
        db.add(student)

    db.commit()
    print("[OK] Database seeded successfully!")
    print("\nDemo credentials (password: password123):")
    for u in users_data:
        print(f"  {u['role']:15} -> {u['email']}")
    db.close()


if __name__ == "__main__":
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
    seed()
