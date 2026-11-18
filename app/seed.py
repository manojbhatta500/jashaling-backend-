from app.db import SessionLocal
from app.models import UserType
user_types = ["Superadmin", "Engineer", "Operator", "Admin", "Consumer"]
descriptions = [
    "Full system control",
    "System engineering and infrastructure",
    "System operations and monitoring",
    "Partial control and management",
    "Standard customer account",
]

def create_user_types():
    with SessionLocal() as db:
        try:
            # Using standard index looping which you're comfortable with
            for i in range(len(user_types)):
                current_user_type = db.query(UserType).filter(UserType.name == user_types[i]).first()

                if not current_user_type:
                    # Using keyword arguments for safety, referencing lists by index [i]
                    new_user_type = UserType(name=user_types[i], desc=descriptions[i])
                    db.add(new_user_type)
                    db.commit()
                    db.refresh(new_user_type) # Passed the specific object into refresh
                    print(f"The new user type '{user_types[i]}' is created")
                    
                    
        except Exception as e:
            db.rollback()
            print(f"Error seeding user types: {e}")

if __name__ == "__main__":
    create_user_types()