from sqlalchemy import Column, String, Float, Text, Boolean, ForeignKey
from sqlalchemy.orm import relationship

from .base import BaseModel

class Product(BaseModel):
    """Model for products (sisi 'many' dari relasi ke Category)."""
    __tablename__ = 'products'

    name = Column(String(100), nullable=False, index=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False)
    sku = Column(String(50), unique=True, nullable=False)
    is_active = Column(Boolean, default=True)

    category_id = Column(
        ForeignKey('categories.id', ondelete='CASCADE'),
        nullable=False,
        index=True,
    )

    category = relationship('Category', back_populates='products')

    def __repr__(self):
        return f"<Product(name='{self.name}', sku='{self.sku}')>"