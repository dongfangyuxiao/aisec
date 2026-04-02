from typing import Type

from sqlalchemy.orm import Session


class BaseRepository:
    def __init__(self, db: Session, model: Type):
        self.db = db
        self.model = model

    def list(self):
        return self.db.query(self.model).order_by(self.model.id.desc()).all()

    def get(self, item_id: int):
        return self.db.query(self.model).filter(self.model.id == item_id).first()

    def create(self, **kwargs):
        obj = self.model(**kwargs)
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def update(self, item_id: int, **kwargs):
        obj = self.get(item_id)
        if not obj:
            return None
        for key, value in kwargs.items():
            setattr(obj, key, value)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def delete(self, item_id: int):
        obj = self.get(item_id)
        if not obj:
            return False
        self.db.delete(obj)
        self.db.commit()
        return True
