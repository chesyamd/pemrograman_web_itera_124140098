from marshmallow import Schema, fields, validate, EXCLUDE


class _CategorySummarySchema(Schema):
    """Ringkasan kategori untuk disisipkan ke respons Product."""
    id = fields.Integer(dump_only=True)
    name = fields.String(dump_only=True)


class ProductSchema(Schema):
    """Schema serialisasi & validasi penuh untuk Product."""
    id = fields.Integer(dump_only=True)
    name = fields.String(required=True, validate=validate.Length(min=2, max=100))
    description = fields.String(validate=validate.Length(max=500), allow_none=True)
    price = fields.Float(required=True, validate=validate.Range(min=0.01))
    sku = fields.String(required=True, validate=validate.Length(min=5, max=50))
    is_active = fields.Boolean()

    category_id = fields.Integer(required=True, load_only=True)
    category = fields.Nested(_CategorySummarySchema, dump_only=True)

    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class ProductCreateSchema(ProductSchema):
    """Schema untuk POST."""
    pass


class ProductUpdateSchema(Schema):
    """Schema PUT parsial: sku & category_id tidak dapat diubah."""
    name = fields.String(validate=validate.Length(min=2, max=100))
    description = fields.String(validate=validate.Length(max=500), allow_none=True)
    price = fields.Float(validate=validate.Range(min=0.01))
    is_active = fields.Boolean()

class ProductUpdateSchema(Schema):
    """Schema PUT parsial: sku & category_id tidak dapat diubah."""
    name = fields.String(validate=validate.Length(min=2, max=100))
    description = fields.String(validate=validate.Length(max=500), allow_none=True)
    price = fields.Float(validate=validate.Range(min=0.01))
    is_active = fields.Boolean()

    class Meta:
        unknown = EXCLUDE