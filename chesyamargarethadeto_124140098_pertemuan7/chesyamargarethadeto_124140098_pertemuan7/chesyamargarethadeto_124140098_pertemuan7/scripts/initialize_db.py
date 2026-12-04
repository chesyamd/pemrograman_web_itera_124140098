import transaction
from pyramid.paster import get_appsettings, setup_logging
from sqlalchemy import engine_from_config

from ..models import get_database_url, get_session_factory, get_tm_session
from ..models.category import Category
from ..models.product import Product


def main():
    config_uri = 'development.ini'
    setup_logging(config_uri)
    settings = get_appsettings(config_uri)
    settings['sqlalchemy.url'] = get_database_url()

    engine = engine_from_config(settings, 'sqlalchemy.')
    session_factory = get_session_factory(engine)

    with transaction.manager:
        dbsession = get_tm_session(session_factory, transaction.manager)

        # --- Category dulu, karena Product butuh category_id ---
        seed_categories = [
            Category(name='Elektronik', description='Perangkat elektronik dan gadget'),
            Category(name='Aksesoris', description='Pelengkap perangkat elektronik'),
        ]
        categories = {}
        for item in seed_categories:
            existing = dbsession.query(Category).filter_by(name=item.name).first()
            if not existing:
                dbsession.add(item)
                dbsession.flush()   # agar id terisi
                existing = item
            categories[item.name] = existing

        # --- Product, dirujuk lewat objek category ---
        seed_products = [
            Product(name='Laptop Premium', description='High performance laptop',
                    price=1299.99, sku='LP1001', is_active=True,
                    category=categories['Elektronik']),
            Product(name='Smartphone Pro', description='Latest model smartphone',
                    price=899.99, sku='SP2002', is_active=True,
                    category=categories['Elektronik']),
            Product(name='Mouse Wireless', description='Mouse nirkabel ergonomis',
                    price=25.50, sku='MW3003', is_active=True,
                    category=categories['Aksesoris']),
        ]
        for item in seed_products:
            if not dbsession.query(Product).filter_by(sku=item.sku).first():
                dbsession.add(item)


if __name__ == '__main__':
    main()