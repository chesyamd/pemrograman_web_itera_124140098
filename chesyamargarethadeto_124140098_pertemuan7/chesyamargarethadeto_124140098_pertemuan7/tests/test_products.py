from chesyamargarethadeto_124140098_pertemuan7.models.category import Category
from chesyamargarethadeto_124140098_pertemuan7.models.product import Product


def test_product_model(dbsession):
    """Test product model."""
    product = Product(
        name='Test Product',
        price=10.99,
        sku='TEST123',
        category=Category(name='Kategori Uji'),
    )
    dbsession.add(product)
    dbsession.flush()

    assert product.id is not None
    assert product.created_at is not None
    assert product.is_active is True


def test_category_product_relationship(dbsession):
    """Relasi one-to-many: Category.products <-> Product.category."""
    category = Category(name='Aksesoris Relasi')
    dbsession.add(category)
    dbsession.flush()

    product = Product(
        name='Mouse Uji', price=25.50, sku='MOU123', category=category,
    )
    dbsession.add(product)
    dbsession.flush()

    assert product.category_id == category.id      # sisi many -> one
    assert product.category.name == 'Aksesoris Relasi'
    assert product in category.products           # sisi one -> many