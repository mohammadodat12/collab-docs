"""Creates the three demo users if they are not in the database yet."""
from sqlalchemy.orm import Session

from app.models import User

SEED_USERNAMES = ["alice", "bob", "carol"]


def seed_users(db: Session) -> None:
    for username in SEED_USERNAMES:
        exists = db.query(User).filter(User.username == username).first()
        if not exists:
            db.add(User(username=username))
    db.commit()
