from marshmallow import Schema, fields, validate, EXCLUDE


class CategorySchema(Schema):
    """Schema serialisasi & validasi penuh untuk Category."""
    id = fields.Integer(dump_only=True)
    name = fields.String(required=True, validate=validate.Length(min=2, max=100))
    description = fields.String(validate=validate.Length(max=500), allow_none=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class CategoryCreateSchema(CategorySchema):
    """Schema untuk POST: tanpa field tambahan."""
    pass


class CategoryUpdateSchema(Schema):
    """Schema untuk PUT parsial pada Category."""
    name = fields.String(validate=validate.Length(min=2, max=100))
    description = fields.String(validate=validate.Length(max=500), allow_none=True)

class CategoryUpdateSchema(Schema):
    """Schema untuk PUT parsial pada Category."""
    name = fields.String(validate=validate.Length(min=2, max=100))
    description = fields.String(validate=validate.Length(max=500), allow_none=True)

    class Meta:
        unknown = EXCLUDE