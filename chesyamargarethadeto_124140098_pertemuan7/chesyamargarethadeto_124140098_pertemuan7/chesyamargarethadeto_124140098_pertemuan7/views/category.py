from pyramid.httpexceptions import (
    HTTPBadRequest,
    HTTPConflict,
    HTTPNoContent,
    HTTPNotFound,
)
from pyramid.view import view_config
from marshmallow import ValidationError

from ..schemas.category import (
    CategorySchema,
    CategoryCreateSchema,
    CategoryUpdateSchema,
)
from ..schemas.product import ProductSchema
from ..services.category import CategoryService
from ..services.product import ProductService


def _load_json(request):
    try:
        return request.json_body
    except ValueError:
        raise HTTPBadRequest(json={'errors': {'body': ['Invalid JSON payload']}})


@view_config(route_name='api_v1.categories', request_method='GET', renderer='json')
def get_categories(request):
    """Ambil seluruh kategori."""
    categories = CategoryService.get_all_categories(request.dbsession)
    return CategorySchema(many=True).dump(categories)


@view_config(route_name='api_v1.categories', request_method='POST', renderer='json')
def create_category(request):
    """Buat kategori baru (nama unik)."""
    payload = _load_json(request)

    try:
        category_data = CategoryCreateSchema().load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    if CategoryService.get_category_by_name(request.dbsession, category_data['name']):
        raise HTTPConflict(
            json={'errors': {'name': ['Category name already exists']}}
        )

    category = CategoryService.create_category(request.dbsession, category_data)
    request.response.status = 201
    return CategorySchema().dump(category)


@view_config(route_name='api_v1.category', request_method='GET', renderer='json')
def get_category(request):
    """Detail kategori berdasarkan ID."""
    category = CategoryService.get_category_by_id(
        request.dbsession, int(request.matchdict['id'])
    )
    if not category:
        raise HTTPNotFound()
    return CategorySchema().dump(category)


@view_config(route_name='api_v1.category', request_method='PUT', renderer='json')
def update_category(request):
    """Update parsial kategori."""
    category = CategoryService.get_category_by_id(
        request.dbsession, int(request.matchdict['id'])
    )
    if not category:
        raise HTTPNotFound()

    payload = _load_json(request)

    try:
        update_data = CategoryUpdateSchema().load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    if 'name' in update_data:
        duplicate = CategoryService.get_category_by_name(
            request.dbsession, update_data['name']
        )
        if duplicate and duplicate.id != category.id:
            raise HTTPConflict(
                json={'errors': {'name': ['Category name already exists']}}
            )

    updated = CategoryService.update_category(
        request.dbsession, category, update_data
    )
    return CategorySchema().dump(updated)


@view_config(route_name='api_v1.category', request_method='DELETE')
def delete_category(request):
    """Hapus kategori (produk ikut terhapus via ON DELETE CASCADE)."""
    category = CategoryService.get_category_by_id(
        request.dbsession, int(request.matchdict['id'])
    )
    if not category:
        raise HTTPNotFound()

    CategoryService.delete_category(request.dbsession, category)
    return HTTPNoContent()


@view_config(
    route_name='api_v1.category_products', request_method='GET', renderer='json'
)
def get_category_products(request):
    """Daftar produk aktif milik satu kategori (bukti relasi)."""
    category_id = int(request.matchdict['id'])
    category = CategoryService.get_category_by_id(request.dbsession, category_id)
    if not category:
        raise HTTPNotFound()

    products = ProductService.get_products_by_category(request.dbsession, category_id)
    return ProductSchema(many=True).dump(products)