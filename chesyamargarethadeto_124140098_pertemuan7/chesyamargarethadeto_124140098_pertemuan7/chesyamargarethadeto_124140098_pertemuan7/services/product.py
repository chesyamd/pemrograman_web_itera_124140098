from typing import List, Optional

from ..models.product import Product


class ProductService:
    """Service layer untuk seluruh operasi bisnis Product."""

    @staticmethod
    def get_all_products(dbsession) -> List[Product]:
        """Ambil semua produk yang masih aktif (soft delete filter)."""
        return (
            dbsession.query(Product)
            .filter(Product.is_active == True)  # noqa: E712
            .order_by(Product.id)
            .all()
        )

    @staticmethod
    def get_products_by_category(dbsession, category_id: int) -> List[Product]:
        """Ambil semua produk aktif dalam satu kategori."""
        return (
            dbsession.query(Product)
            .filter(Product.category_id == category_id)
            .filter(Product.is_active == True)  # noqa: E712
            .order_by(Product.id)
            .all()
        )

    @staticmethod
    def get_product_by_id(dbsession, product_id: int) -> Optional[Product]:
        """Ambil produk berdasarkan primary key."""
        return dbsession.get(Product, product_id)

    @staticmethod
    def get_product_by_sku(dbsession, sku: str) -> Optional[Product]:
        """Ambil produk berdasarkan SKU (untuk validasi keunikan)."""
        return dbsession.query(Product).filter(Product.sku == sku).first()

    @staticmethod
    def create_product(dbsession, product_data: dict) -> Product:
        """Buat produk baru."""
        product = Product(**product_data)
        dbsession.add(product)
        dbsession.flush()
        return product

    @staticmethod
    def update_product(dbsession, product: Product, update_data: dict) -> Product:
        """Perbarui produk (parsial)."""
        for field, value in update_data.items():
            setattr(product, field, value)
        dbsession.add(product)
        dbsession.flush()
        return product

    @staticmethod
    def delete_product(dbsession, product: Product) -> None:
        """Soft delete: ubah is_active menjadi False."""
        product.is_active = False
        dbsession.add(product)
        dbsession.flush()