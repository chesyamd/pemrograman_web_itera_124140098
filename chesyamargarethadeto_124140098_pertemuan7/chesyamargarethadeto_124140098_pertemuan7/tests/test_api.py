from chesyamargarethadeto_124140098_pertemuan7.models.category import Category
from chesyamargarethadeto_124140098_pertemuan7.models.product import Product


def _payload(**overrides):
    """Helper: payload dasar untuk POST produk."""
    data = {
        'name': 'Produk Baru',
        'description': 'Deskripsi produk',
        'price': 99.99,
        'sku': 'NP1234',
        'is_active': True,
    }
    data.update(overrides)
    return data


# ---------------- Endpoint 1: GET /api/v1/products ----------------

def test_get_products_empty(testapp):
    res = testapp.get('/api/v1/products', status=200)
    assert res.json == []


def test_get_products_list(testapp, dbsession):
    category = Category(name='Elektronik API')
    dbsession.add(category)
    dbsession.flush()

    dbsession.add(Product(
        name='Laptop API', price=1299.99, sku='LAP100', category=category,
    ))
    dbsession.flush()

    res = testapp.get('/api/v1/products', status=200)
    assert len(res.json) == 1
    assert res.json[0]['name'] == 'Laptop API'
    assert res.json[0]['category']['name'] == 'Elektronik API'

# ---------------- Endpoint 2: POST /api/v1/products ----------------

def test_create_product_success(testapp, dbsession):
    category = Category(name='Elektronik POST')
    dbsession.add(category)
    dbsession.flush()

    res = testapp.post_json(
        '/api/v1/products', _payload(category_id=category.id), status=201,
    )
    assert res.json['id'] is not None
    assert res.json['sku'] == 'NP1234'

    stored = dbsession.query(Product).filter_by(sku='NP1234').first()
    assert stored is not None
    assert stored.category_id == category.id


def test_create_product_invalid_payload(testapp, dbsession):
    """Validasi Marshmallow: nama pendek & price < 0.01 -> 400."""
    category = Category(name='Elektronik Validasi')
    dbsession.add(category)
    dbsession.flush()

    res = testapp.post_json(
        '/api/v1/products',
        _payload(name='A', price=0, category_id=category.id),
        status=400,
    )
    assert 'name' in res.json['errors']
    assert 'price' in res.json['errors']


def test_create_product_duplicate_sku(testapp, dbsession):
    category = Category(name='Elektronik Duplikat')
    dbsession.add(category)
    dbsession.flush()

    testapp.post_json(
        '/api/v1/products', _payload(category_id=category.id), status=201,
    )
    res = testapp.post_json(
        '/api/v1/products', _payload(category_id=category.id), status=400,
    )
    assert 'sku' in res.json['errors']


def test_create_product_category_not_found(testapp):
    """Validasi relasi: category_id tidak ada -> 400."""
    res = testapp.post_json(
        '/api/v1/products', _payload(category_id=999999), status=400,
    )
    assert 'category_id' in res.json['errors']


# ---------------- Endpoint 3: GET /api/v1/products/{id} ----------------

def test_get_product_detail(testapp, dbsession):
    category = Category(name='Elektronik Detail')
    dbsession.add(category)
    dbsession.flush()
    product = Product(
        name='Produk Detail', price=10.0, sku='DET123', category=category,
    )
    dbsession.add(product)
    dbsession.flush()

    res = testapp.get(f'/api/v1/products/{product.id}', status=200)
    assert res.json['id'] == product.id
    assert res.json['sku'] == 'DET123'


def test_get_product_not_found(testapp):
    testapp.get('/api/v1/products/999999', status=404)


# ---------------- Endpoint 4: PUT /api/v1/products/{id} ----------------

def test_update_product_sku_immutable(testapp, dbsession):
    """PUT parsial: sku TIDAK berubah walau dikirim klien."""
    category = Category(name='Elektronik Update')
    dbsession.add(category)
    dbsession.flush()
    product = Product(
        name='Nama Lama', price=10.0, sku='UPD123', category=category,
    )
    dbsession.add(product)
    dbsession.flush()

    res = testapp.put_json(
        f'/api/v1/products/{product.id}',
        {'name': 'Nama Baru', 'price': 55.5, 'sku': 'HACKED'},
        status=200,
    )
    assert res.json['name'] == 'Nama Baru'
    assert res.json['price'] == 55.5
    assert res.json['sku'] == 'UPD123'      # <- bukti Pilihan B


# ---------------- Endpoint 5: DELETE /api/v1/products/{id} ----------------

def test_delete_product_soft_delete(testapp, dbsession):
    category = Category(name='Elektronik Delete')
    dbsession.add(category)
    dbsession.flush()
    product = Product(
        name='Produk Hapus', price=10.0, sku='DEL123', category=category,
    )
    dbsession.add(product)
    dbsession.flush()

    testapp.delete(f'/api/v1/products/{product.id}', status=204)

    # Baris tetap ada di database, hanya is_active berubah
    stored = dbsession.query(Product).filter_by(sku='DEL123').first()
    assert stored is not None
    assert stored.is_active is False

    # Tidak lagi tampil di daftar maupun detail
    assert testapp.get('/api/v1/products', status=200).json == []
    testapp.get(f'/api/v1/products/{product.id}', status=404)


# ---------------- Endpoint kategori + relasi ----------------

def test_get_category_products(testapp, dbsession):
    """Bukti relasi: GET /api/v1/categories/{id}/products."""
    category = Category(name='Kategori Relasi')
    dbsession.add(category)
    dbsession.flush()
    dbsession.add(Product(
        name='Produk Relasi', price=5.0, sku='REL123', category=category,
    ))
    dbsession.flush()

    res = testapp.get(f'/api/v1/categories/{category.id}/products', status=200)
    assert len(res.json) == 1
    assert res.json[0]['sku'] == 'REL123'


def test_category_duplicate_name(testapp, dbsession):
    dbsession.add(Category(name='Kategori Duplikat'))
    dbsession.flush()
    testapp.post_json(
        '/api/v1/categories', {'name': 'Kategori Duplikat'}, status=409,
    )


def test_cors_preflight(testapp):
    res = testapp.options('/api/v1/products', status=200)
    assert res.headers['Access-Control-Allow-Origin'] == '*'