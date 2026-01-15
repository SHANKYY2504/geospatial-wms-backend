from sqlalchemy.orm import Session
from app.models.user import User
from app.core.security import get_password_hash

def init_db(db: Session) -> None:

    user_a = db.query(User).filter(User.username == "userA").first()
    if not user_a:
        user_a = User(
            username="userA",
            hashed_password=get_password_hash("passwordA"),
        )
        db.add(user_a)
        print("Creating User A...")
        
    user_b = db.query(User).filter(User.username == "userB").first()
    if not user_b:
        user_b = User(
            username="userB",
            hashed_password=get_password_hash("passwordB"),
        )
        db.add(user_b)
        print("Creating User B...")
    
    db.commit()