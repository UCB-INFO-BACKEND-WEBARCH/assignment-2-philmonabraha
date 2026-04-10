from marshmallow import Schema, ValidationError, fields, validate, validates

from .models import Category

HEX_COLOR_RE = r"^#[0-9A-Fa-f]{6}$"


class CategoryNestedSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(dump_only=True)
    color = fields.Str(allow_none=True, dump_only=True)


class TaskListSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(dump_only=True)
    completed = fields.Bool(dump_only=True)


class TaskOutputSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True)
    description = fields.Str(allow_none=True)
    completed = fields.Bool()
    due_date = fields.DateTime(format="iso", allow_none=True)
    category_id = fields.Int(allow_none=True)
    category = fields.Nested(CategoryNestedSchema, dump_only=True, allow_none=True)
    created_at = fields.DateTime(format="iso", dump_only=True)
    updated_at = fields.DateTime(format="iso", dump_only=True)


class TaskCreateSchema(Schema):
    title = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    description = fields.Str(
        allow_none=True, validate=validate.Length(max=500), load_default=None
    )
    due_date = fields.DateTime(format="iso", allow_none=True, load_default=None)
    category_id = fields.Int(allow_none=True, load_default=None)

    @validates("category_id")
    def validate_category_id(self, value, **_kwargs):
        if value is None:
            return
        if Category.query.session.get(Category, value) is None:
            raise ValidationError("Category does not exist.")


class TaskUpdateSchema(Schema):
    title = fields.Str(validate=validate.Length(min=1, max=100))
    description = fields.Str(allow_none=True, validate=validate.Length(max=500))
    completed = fields.Bool()
    due_date = fields.DateTime(format="iso", allow_none=True)
    category_id = fields.Int(allow_none=True)

    @validates("category_id")
    def validate_category_id(self, value, **_kwargs):
        if value is None:
            return
        if Category.query.session.get(Category, value) is None:
            raise ValidationError("Category does not exist.")


class CategoryCreateSchema(Schema):
    name = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    color = fields.Str(
        allow_none=True,
        load_default=None,
        validate=validate.Regexp(
            HEX_COLOR_RE, error="Color must be a valid hex code like #FF5733."
        ),
    )


class CategoryListSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(dump_only=True)
    color = fields.Str(allow_none=True, dump_only=True)
    task_count = fields.Int(dump_only=True)


class CategoryDetailSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(dump_only=True)
    color = fields.Str(allow_none=True, dump_only=True)
    tasks = fields.List(fields.Nested(TaskListSchema), dump_only=True)
