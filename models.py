from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from datetime import datetime

class Base(DeclarativeBase):
    pass

class URL(Base):
    __tablename__ = 'urls'

    id: Mapped[int] = mapped_column(primary_key=True)
    original_url: Mapped[str] = mapped_column(nullable=False)
    short_url: Mapped[str] = mapped_column(unique=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    views: Mapped[int] = mapped_column(default=0)

    def __repr__(self):
        return f"""<URL(id={self.id}, 
        original_url='{self.original_url}', 
        short_url='{self.short_url}', 
        created_at='{self.created_at}', 
        views={self.views})>"""
