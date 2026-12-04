from typing import List, Optional

from ..models.category import Category


class CategoryService:
    """Service layer untuk seluruh operasi bisnis Category."""

    @staticmethod
    def get_all_categories(dbsession) -> List[Category]:
        """Ambil semua kategori (urut nama)."""
        return dbsession.query(Category).order_by(Category.name).all()

    @staticmethod
    def get_category_by_id(dbsession, category_id: int) -> Optional[Category]:
        """Ambil kategori berdasarkan primary key."""
        return dbsession.get(Category, category_id)

    @staticmethod
    def get_category_by_name(dbsession, name: str) -> Optional[Category]:
        """Ambil kategori berdasarkan nama (validasi duplikat)."""
        return dbsession.query(Category).filter(Category.name == name).first()

    @staticmethod
    def create_category(dbsession, category_data: dict) -> Category:
        """Buat kategori baru."""
        category = Category(**category_data)
        dbsession.add(category)
        dbsession.flush()
        return category

    @staticmethod
    def update_category(dbsession, category: Category, update_data: dict) -> Category:
        """Perbarui field kategori yang dikirim saja (parsial)."""
        for field, value in update_data.items():
            setattr(category, field, value)
        dbsession.add(category)
        dbsession.flush()
        return category

    @staticmethod
    def delete_category(dbsession, category: Category) -> None:
        """Hapus kategori (hard delete, produk ikut terhapus via ON DELETE CASCADE)."""
        dbsession.delete(category)
        dbsession.flush()