def includeme(config):
    """Configure routes."""
    config.add_static_view('static', 'static', cache_max_age=3600)
    config.add_route('home', '/')

    # Endpoint utama produk
    config.add_route('api_v1.products', '/api/v1/products')
    config.add_route('api_v1.product', r'/api/v1/products/{id:\d+}')

    # Daftarkan pola paling spesifik DULU agar tidak tertelan pola umum
    config.add_route(
        'api_v1.category_products',
        r'/api/v1/categories/{id:\d+}/products',
    )
    config.add_route('api_v1.category', r'/api/v1/categories/{id:\d+}')
    config.add_route('api_v1.categories', '/api/v1/categories')