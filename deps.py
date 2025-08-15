from fastapi import Depends
from .db import get_db
from sqlalchemy.orm import Session

def get_db_dep(db: Session = Depends(get_db)) -> Session:
    return db
