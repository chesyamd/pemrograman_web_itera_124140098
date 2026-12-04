# Import views to register them
from .default import my_view
from .notfound import notfound_view
from .product import (
    get_products,
    create_product,
    get_product,
    update_product,
    delete_product,
)
from .category import (
    get_categories,
    create_category,
    get_category,
    update_category,
    delete_category,
    get_category_products,
)
from .cors import cors_options_view