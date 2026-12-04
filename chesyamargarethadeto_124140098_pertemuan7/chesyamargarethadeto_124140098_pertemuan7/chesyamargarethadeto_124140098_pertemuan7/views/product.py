from pyramid.httpexceptions import (
    HTTPBadRequest,
    HTTPNoContent,
    HTTPNotFound,
)
from pyramid.view import view_config
from marshmallow import ValidationError

from ..schemas.product import (
    ProductSchema,
    ProductCreateSchema,
    ProductUpdateSchema,
)
from ..services.category import CategoryService
from ..services.product import ProductService


def _load_json(request):
    """Ambil body JSON; 400 bila body bukan JSON valid."""
    try:
        return request.json_body
    except ValueError:
        raise HTTPBadRequest(json={'errors': {'body': ['Invalid JSON payload']}})


@view_config(route_name='api_v1.products', request_method='GET', renderer='json')
def get_products(request):
    """Ambil seluruh produk aktif."""
    products = ProductService.get_all_products(request.dbsession)
    return ProductSchema(many=True).dump(products)


@view_config(route_name='api_v1.products', request_method='POST', renderer='json')
def create_product(request):
    """Buat produk baru (validasi + FK kategori + SKU unik)."""
    payload = _load_json(request)

    try:
        product_data = ProductCreateSchema().load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    # Validasi relasi: category_id harus merujuk kategori yang ada
    category = CategoryService.get_category_by_id(
        request.dbsession, product_data['category_id']
    )
    if not category:
        raise HTTPBadRequest(
            json={'errors': {'category_id': ['Category not found']}}
        )

    # Aturan bisnis: SKU harus unik
    if ProductService.get_product_by_sku(request.dbsession, product_data['sku']):
        raise HTTPBadRequest(
            json={'errors': {'sku': ['Product with this SKU already exists']}}
        )

    product = ProductService.create_product(request.dbsession, product_data)
    request.response.status = 201
    return ProductSchema().dump(product)


@view_config(route_name='api_v1.product', request_method='GET', renderer='json')
def get_product(request):
    """Detail produk aktif berdasarkan ID."""
    product_id = int(request.matchdict['id'])
    product = ProductService.get_product_by_id(request.dbsession, product_id)
    if not product or not product.is_active:
        raise HTTPNotFound()
    return ProductSchema().dump(product)


@view_config(route_name='api_v1.product', request_method='PUT', renderer='json')
def update_product(request):
    """Update parsial produk."""
    product_id = int(request.matchdict['id'])
    product = ProductService.get_product_by_id(request.dbsession, product_id)
    if not product or not product.is_active:
        raise HTTPNotFound()

    payload = _load_json(request)

    try:
        update_data = ProductUpdateSchema().load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    updated = ProductService.update_product(
        request.dbsession, product, update_data
    )
    return ProductSchema().dump(updated)


@view_config(route_name='api_v1.product', request_method='DELETE')
def delete_product(request):
    """Soft delete produk."""
    product_id = int(request.matchdict['id'])
    product = ProductService.get_product_by_id(request.dbsession, product_id)
    if not product or not product.is_active:
        raise HTTPNotFound()

    ProductService.delete_product(request.dbsession, product)
    return HTTPNoContent()