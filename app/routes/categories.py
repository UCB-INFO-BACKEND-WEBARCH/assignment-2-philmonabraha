from flask import Blueprint, jsonify, request
from marshmallow import ValidationError

from ..extensions import db
from ..models import Category
from ..schemas import CategoryCreateSchema, CategoryDetailSchema, CategoryListSchema

categories_bp = Blueprint("categories", __name__)

category_create_schema = CategoryCreateSchema()
category_list_schema = CategoryListSchema(many=True)
category_detail_schema = CategoryDetailSchema()


@categories_bp.get("/categories")
def get_categories():
    categories = Category.query.order_by(Category.name.asc()).all()
    results = [
        {
            "id": category.id,
            "name": category.name,
            "color": category.color,
            "task_count": len(category.tasks),
        }
        for category in categories
    ]
    return jsonify({"categories": category_list_schema.dump(results)}), 200


@categories_bp.get("/categories/<int:category_id>")
def get_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": "Category not found"}), 404
    return jsonify(category_detail_schema.dump(category)), 200


@categories_bp.post("/categories")
def create_category():
    payload = request.get_json(silent=True) or {}

    try:
        data = category_create_schema.load(payload)
    except ValidationError as err:
        return jsonify({"errors": err.messages}), 400

    existing = Category.query.filter_by(name=data["name"]).first()
    if existing is not None:
        return (
            jsonify({"errors": {"name": ["Category with this name already exists."]}}),
            400,
        )

    category = Category(**data)
    db.session.add(category)
    db.session.commit()
    return jsonify(category_detail_schema.dump(category)), 201


@categories_bp.delete("/categories/<int:category_id>")
def delete_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": "Category not found"}), 404

    if category.tasks:
        return (
            jsonify(
                {
                    "error": (
                        "Cannot delete category with existing tasks. "
                        "Move or delete tasks first."
                    )
                }
            ),
            400,
        )

    db.session.delete(category)
    db.session.commit()
    return jsonify({"message": "Category deleted"}), 200
