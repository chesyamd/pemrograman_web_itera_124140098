from sqlalchemy import Column, String, Text
from sqlalchemy.orm import relationship

from .base import BaseModel

class Category(BaseModel):
    """Model for product categories (sisi 'one' dari relasi one-to-many)."""
    __tablename__ = 'categories'

    name = Column(String(100), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=True)

    products = relationship(
        'Product',
        back_populates='category',
        cascade='all, delete-orphan',
        passive_deletes=True,
        lazy='select',
    )

    def __repr__(self):
        return f"<Category(name='{self.name}')>"